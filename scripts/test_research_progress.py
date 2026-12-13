"""Exercise the public dashboard using only disposable local records."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

import research_progress as progress
import research_queue as queue


class Dashboard(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.config = queue.default_config()
        queue.save_config(self.root, self.config)
        self.folder = self.root / "experiments/friction"
        self.run = self.folder / "runs/2026-12-13-01-contrast"
        self.item = dict(state="queued", id="q-0001", priority=1, topic="M01", attempts=0,
                         title="Change | speed?", hypothesis_id="friction",
                         created_by="designer", created_at="2026-12-13T20:06:06Z")

    def question(self):
        queue.write_json(self.folder / "hypothesis.json",
                         dict(title=self.item["title"], topic="M01", ready=False, next_action="Wait for samples."))

    def page(self):
        return progress.render(self.root)[progress.PAGE]

    def test_generated_files_and_read_only_freshness_check(self):
        with self.assertRaisesRegex(ValueError, "stale PROGRESS.md"):
            progress.refresh(self.root, check=True)
        self.assertFalse((self.root / progress.PAGE).exists())
        progress.refresh(self.root)
        self.assertIn("The queue is empty.", self.page())
        graphic = self.root / progress.GRAPHIC
        ElementTree.parse(graphic)
        progress.refresh(self.root, check=True)
        graphic.write_text("stale", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "progress.svg"):
            progress.refresh(self.root, check=True)
        self.assertEqual(graphic.read_text(encoding="utf-8"), "stale")

    def test_unassigned_and_held_are_separate_from_queue_counts(self):
        self.question()
        self.assertIn("On hold | Wait for samples.", self.page())
        self.assertIn("0 of 1 hypotheses have results", self.page())
        queue.write_json(self.root / "experiments/flow/hypothesis.json",
                         dict(title="Flow?", topic="M08", ready=True, next_action="Register."))
        self.assertIn("Unassigned | Register.", self.page())
        self.assertIn("1 on hold", self.page())

    def test_dead_letter_and_markdown_cells(self):
        self.question()
        self.item.update(state="dead", attempts=3)
        self.config["items"].append(self.item)
        queue.save_config(self.root, self.config)
        queue.write_json(queue.dead_path(self.root, self.item["id"]),
                         dict(reason="Review\n<needed> @team", last_agent="runner"))
        page = self.page()
        self.assertIn("designer<br>2026-12-14 01:36", page)
        self.assertIn("Needs help | Last · runner", page)
        self.assertIn(r"Change \| speed?", page)
        self.assertIn("Review &lt;needed&gt; &#64;team", page)
        self.assertNotIn("Wait for samples.", page)

    def test_reviewed_queue_run_waits_for_completion_and_uses_review_outcome(self):
        self.question()
        self.config["items"].append(self.item)
        queue.save_config(self.root, self.config)
        before = self.page()
        queue.write_json(self.run / "plan.json", dict(origin="prospective", mode="analytic"))
        queue.write_json(self.run / "result.json", dict(outcome="positive", decision="advance",
                                                        executor="runner", design_commit="a" * 40))
        self.assertEqual(before, self.page())
        queue.write_json(self.run / "result-review.json",
                         dict(reviewer="verifier", status="inconclusive",
                              conclusion="inconclusive", result_commit="b" * 40))
        self.assertEqual(before, self.page())
        self.item.update(state="done", completed_by="closer", outcome="inconclusive", decision="retest",
                         claimed_at="2026-12-13T21:00:00Z", completed_at="2026-12-13T22:01:02Z",
                         run_path=self.run.relative_to(self.root).as_posix())
        queue.save_config(self.root, self.config)
        with patch.object(progress, "commit_times", return_value={"a" * 40: 20, "b" * 40: 100}):
            page = self.page()
        self.assertIn("Held 1h 1m 2s", page)
        self.assertIn("Inconclusive · retest | runner | [verifier]", page)
        self.assertIn("[1m 20s]", page)
        self.assertIn("| closer | 0 | 0 | 1 | 0 | 0 |", page)
        self.assertNotIn("Positive", page)

    def test_repeats_do_not_inflate_coverage_or_invent_credits(self):
        self.question()
        for name in ("2026-12-12-01-first", "2026-12-13-01-second"):
            folder = self.run.parent / name
            queue.write_json(folder / "plan.json", dict(origin="historical", mode="public-data"))
            queue.write_json(folder / "result.json", dict(outcome="negative", decision="drop"))
        page = self.page()
        self.assertIn("1 of 1 hypotheses have results** across 2 attempts", page)
        self.assertIn("2026-12-13 | 0 | 1 | 1 |", page)
        self.assertEqual(page.count("Unrecorded | Historical | [Unrecorded]"), 2)
        self.assertLess(page.index("01-second/REPORT.md"), page.index("01-first/REPORT.md"))
        self.assertEqual(progress.elapsed(-1), "Unrecorded")


if __name__ == "__main__":
    unittest.main()
