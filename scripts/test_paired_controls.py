"""Offline checks for published planning calculations and the assignment sheet."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import paired_gain
import pilot_schedule
import probe_order
import rotational_margin


class PlanningChecks(unittest.TestCase):
    def test_frozen_examples(self):
        root = Path(__file__).resolve().parents[1]
        for file, value in (
            ("experiments/paired-label-sensitivity/runs/2026-12-12-01-gain-bounds/gain-grid.json", paired_gain.grid()),
            ("experiments/second-cut-history/runs/2026-12-12-01-order-bias/order-grid.json", probe_order.evaluate()),
        ):
            self.assertEqual(json.loads((root / file).read_text(encoding="utf-8")),
                             json.loads(json.dumps(value)))

    def test_small_exact_gain_cases(self):
        for a, b, cap in product(range(-1, 6), range(-1, 6), range(6)):
            gains = [abs(a - x) - abs(b - y) for x, y in product(range(5), repeat=2)
                     if abs(x - y) <= cap]
            self.assertEqual(paired_gain.gain_bounds(a, b, 0, 4, cap), (min(gains), max(gains)))
        self.assertEqual(paired_gain.gain_bounds(1, 2, 1, 1, 0), (-1, -1))
        with self.assertRaises(ValueError):
            paired_gain.gain_bounds(1, 2, 3, 2, 0)

    def test_geometric_bound_and_public_example(self):
        root = Path(__file__).resolve().parents[1]
        panel = root / "experiments/reference-speed-rpm/runs/2026-12-12-01-rotation/rotation.json"
        output = root / "experiments/diameter-order-budget/runs/2026-12-12-01-feasibility/margins.json"
        observed = rotational_margin.example(json.loads(panel.read_text(encoding="utf-8")))
        for key, saved in json.loads(output.read_text(encoding="utf-8")).items():
            for rule, expected in saved["minimum_fraction"].items():
                self.assertAlmostEqual(observed[key]["minimum_fraction"][rule], expected, places=12)
            self.assertEqual(observed[key]["feasible_at_two_percent"], saved["feasible_at_two_percent"])
        # With one common RPM the relative minimax error is the diameter
        # difference divided by the diameter sum, regardless of target speed.
        self.assertAlmostEqual(rotational_margin.minimum_fraction(30, 50, 100, 0), 0.25)
        self.assertEqual(rotational_margin.minimum_fraction(40, 40, 100, 0), 0)
        for args in ((0, 50, 1, 0), (50, 40, 1, 0), (40, 50, float("nan"), 0), (1, 1, 1, -1)):
            with self.assertRaises(ValueError):
                rotational_margin.minimum_fraction(*args)

    def test_adjacent_orders_and_lands(self):
        for n, land in product((6, 8, 10), ("near", "far", "either")):
            items = list(pilot_schedule.assignments(9, n, "example", land))
            self.assertEqual(items, list(pilot_schedule.assignments(9, n, "example", land)))
            self.assertEqual(len({r["visit_id"] for r in items}), 9*n)
            keys = ("pre_image_id", "reserved_post_image_id")
            self.assertEqual(len({r[k] for r in items for k in keys}), 18*n)
            for e in range(1, 10):
                edge = [r for r in items if r["edge_slot"] == e]
                for i in range(0, n, 2):
                    self.assertEqual({r["assigned_order"] for r in edge[i:i+2]}, {"AB", "BA"})
                if land == "either":
                    for i in range(0, n-3, 4):
                        combos = Counter((r["assigned_order"], r["assigned_first_land"])
                                         for r in edge[i:i+4])
                        self.assertEqual(combos, Counter(product(("AB", "BA"), ("near", "far"))))
                else:
                    self.assertEqual({r["assigned_first_land"] for r in edge}, {land})

    def test_private_sheet_never_overwrites(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(
                pilot_schedule, "__file__", str(Path(temp) / "scripts" / "pilot_schedule.py")):
            path = pilot_schedule.prepare("example", 1, 4, "either", "seed")
            before = path.read_bytes()
            with self.assertRaises(FileExistsError):
                pilot_schedule.prepare("example", 1, 4, "either", "other")
            self.assertEqual(path.read_bytes(), before)
            with self.assertRaises(ValueError):
                pilot_schedule.prepare("../other", 1, 4, "either", "seed")
            with self.assertRaises(ValueError):
                pilot_schedule.prepare("odd", 1, 5, "either", "seed")
