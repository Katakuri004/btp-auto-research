"""Offline file and arithmetic checks. No lab images or private readings."""
import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pilot_schedule
import wear_readings as wear


class WearSheets(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        with patch.object(pilot_schedule, "__file__", str(Path(temp.name) / "scripts" / "pilot_schedule.py")):
            assigned = pilot_schedule.prepare("demo", 1, 4, "either", "offline")
        self.root = assigned.parent
        self.store = self.root / "optics"
        self.visits = list(wear.table(assigned, ["visit_id"]))
        for row, pre, post in zip(self.visits, ["acquired", "acquired", "missing", "unusable"],
                                  ["acquired", "unplanned", "acquired", "missing"]):
            row.update(pre_status=pre, post_status=post)
        self.save_visits()

    def save_visits(self):
        with (self.root / "actual.csv").open("w", newline="", encoding="utf-8") as f:
            out = csv.DictWriter(f, fieldnames=list(self.visits[0]))
            out.writeheader()
            out.writerows(self.visits)

    def sheet(self):
        wear.prepare(self.root, 3)
        rows = list(wear.table(self.store / "blind.csv", wear.FIELDS))
        for row in rows:
            row.update(boundary="visible", suspected_deposit="no",
                       width_mm={"1": "0", "2": "0.15", "3": "0.21"}[row["station"]])
        return rows

    def collect(self, code, rows):
        wear.write(self.store / (code + ".csv"), wear.FIELDS, rows)
        wear.summarize(self.root, code)
        summary = wear.table(self.store / (code + "-summary.csv"), ["phase"])
        return {(r["visit_id"], r["phase"]): r for r in summary}

    def test_blind_and_separate(self):
        rows = self.sheet()
        self.assertEqual(len(rows), 12)
        self.assertEqual(list(rows[0]), list(wear.FIELDS))
        ids = [r["image_id"] for r in rows]
        self.assertEqual(ids, sorted(ids))
        self.assertEqual(len(set(ids)), 4)
        self.assertTrue(set(ids).isdisjoint(r["visit_id"] for r in self.visits))
        for row in rows:
            if row["image_id"] == self.visits[0]["pre_image_id"]:
                row["suspected_deposit"] = {"1": "no", "2": "yes", "3": "unknown"}[row["station"]]
        summary = self.collect("r1", reversed(rows))
        self.assertEqual(len(summary), 8)
        first = summary["E001-V001", "pre"]
        self.assertAlmostEqual(float(first["pre_mean_mm"]), 0.12)
        self.assertEqual(first["peak_mm"], "0.21")
        self.assertEqual(first["deposit"], "yes")
        self.assertEqual(first["post_check_mm"], "")
        self.assertEqual(summary["E001-V002", "post"]["status"], "unplanned")
        for phase in ("pre", "post"):
            self.assertEqual(summary["E001-V003", phase]["pre_mean_mm"], "")
        self.assertTrue(summary["E001-V003", "post"]["post_check_mm"])
        self.assertEqual(summary["E001-V004", "pre"]["status"], "unusable")
        with self.assertRaises(FileExistsError):
            wear.summarize(self.root, "r1")
        with self.assertRaises(FileExistsError):
            wear.prepare(self.root, 4)

    def test_no_partial_mean_or_substitution(self):
        rows = self.sheet()
        for row in rows:
            if row["image_id"] == self.visits[0]["pre_image_id"] and row["station"] == "2":
                row.update(boundary="hidden", width_mm="", suspected_deposit="unknown")
            if row["image_id"] == self.visits[1]["pre_image_id"]:
                row.update(boundary="datum-failed", width_mm="")
        summary = self.collect("r2", rows)
        first = summary["E001-V001", "pre"]
        self.assertEqual((first["visible"], first["required"]), ("2", "3"))
        self.assertEqual((first["issue"], first["deposit"]), ("hidden", "unknown"))
        self.assertEqual(first["peak_mm"], "")
        self.assertEqual(first["pre_mean_mm"], "")
        self.assertTrue(summary["E001-V001", "post"]["post_check_mm"])
        self.assertEqual(summary["E001-V002", "pre"]["issue"], "datum-failed")
        self.assertEqual(summary["E001-V002", "pre"]["pre_mean_mm"], "")

    def test_bad_cells_and_incomplete_returns(self):
        rows = self.sheet()
        for i, error in enumerate((
            {"width_mm": "-0.5"}, {"width_mm": "inf"}, {"width_mm": "nan"}, {"width_mm": ""},
            {"boundary": "hidden"}, {"boundary": "uncertain"}, {"boundary": ""},
            {"boundary": "datum-failed", "width_mm": ""}, {"suspected_deposit": ""},
            {"station": "9"}, {"image_id": "I00000000000000000000"},
        )):
            with self.subTest(error=error), self.assertRaises(ValueError):
                self.collect(f"case{i}", [{**rows[0], **error}, *rows[1:]])
        for code, bad in (("drop", rows[1:]), ("dup", [*rows, rows[0]])):
            with self.assertRaises(ValueError):
                self.collect(code, bad)
        self.assertEqual(list(self.store.glob("*-summary.csv")), [])

    def test_assignment_integrity(self):
        for bad in ({"pre_status": "unplanned"}, {"post_status": ""},
                    {"reserved_post_image_id": self.visits[1]["pre_image_id"]}):
            original = self.visits[0]
            self.visits[0] = {**original, **bad}
            self.save_visits()
            with self.assertRaises(ValueError):
                wear.inventory(self.root)
            self.visits[0] = original
        self.visits.pop()
        self.save_visits()
        with self.assertRaises(ValueError):
            wear.prepare(self.root, 3)
        self.assertFalse(self.store.exists())

    def test_freeze(self):
        self.sheet()
        self.visits[0]["pre_status"] = "missing"
        self.save_visits()
        with self.assertRaisesRegex(ValueError, "changed since"):
            wear.summarize(self.root, "r1")
        with self.assertRaises(ValueError):
            wear.summarize(self.root, "../test")
        with (self.root / "assigned.csv").open("a", encoding="utf-8") as file:
            file.write("\n")
        with self.assertRaisesRegex(ValueError, "digest"):
            wear.inventory(self.root)

    def test_all_missing(self):
        for row in self.visits:
            row.update(pre_status="missing", post_status="unplanned")
        self.save_visits()
        wear.prepare(self.root, 3)
        summary = self.collect("r3", [])
        self.assertEqual(len(summary), 8)
        self.assertTrue(all(r["pre_mean_mm"] == r["post_check_mm"] == "" for r in summary.values()))
