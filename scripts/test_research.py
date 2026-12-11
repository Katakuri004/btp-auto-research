import json
from pathlib import Path
import tempfile
import unittest

import research


class ResearchLedgerTest(unittest.TestCase):
    def test_canonical_plan_fingerprint(self):
        first = json.loads('{\r\n"mode": "analytic", "metric": "seconds"\r\n}')
        second = json.loads('{"metric":"seconds","mode":"analytic"}')
        self.assertEqual(research.fingerprint(first), research.fingerprint(second))
        second["metric"] = "millimetres"
        self.assertNotEqual(research.fingerprint(first), research.fingerprint(second))

    def test_reject_private_or_external_artifact(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "data").mkdir()
            (root / "data/private.csv").touch()
            (root / "report.md").touch()
            self.assertEqual(research.repo_file(root, "report.md"), root / "report.md")
            for bad in ("data/private.csv", "../report.md", "C:/report.md"):
                with self.subTest(path=bad), self.assertRaises(ValueError):
                    research.repo_file(root, bad)

    def test_detect_changed_frozen_plan(self):
        case = research.ROOT / "experiments/extradrey-cross-speed-coverage/runs/2026-12-11-01-coverage"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            folder = root / case.name
            folder.mkdir()
            plan = research.record(case / "plan.json")
            plan["negative_if"] = "A changed rule"
            (folder / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
            (folder / "result.json").write_bytes((case / "result.json").read_bytes())
            with self.assertRaisesRegex(ValueError, "different plan"):
                research.check_attempt(root, plan["hypothesis_id"], folder, set())

    def test_capture_only_metered_fields(self):
        events = [
            json.dumps({"type": "item.completed", "item": {"text": "hidden message"}}),
            json.dumps({"type": "turn.completed", "usage": {"input_tokens": 200,
                        "cached_input_tokens": 100, "output_tokens": 10, "reasoning_output_tokens": 5}}),
        ]
        row = research.usage_from_events(events, "test")
        self.assertEqual(row["input_tokens"], 200)
        self.assertEqual(set(row), {"stage", "source", *research.COUNTS})
        self.assertNotIn("hidden message", json.dumps(row))
        self.assertIsNone(research.usage_from_events(events[:1], "test")["input_tokens"])
        with self.assertRaisesRegex(ValueError, "multiple"):
            research.usage_from_events(events * 2, "test")

    def test_real_records_have_migrated_decisions(self):
        entries, attempts = research.inspect()
        self.assertGreaterEqual(attempts, 3)
        state = {entry[1]: (entry[3], entry[4]) for entry in entries}
        self.assertEqual(state["extradrey-cross-speed-coverage"], ("negative / drop", False))
        self.assertEqual(state["extradrey-exposure-baseline"], ("positive / advance", True))


if __name__ == "__main__":
    unittest.main()
