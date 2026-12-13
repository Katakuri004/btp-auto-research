from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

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
        cases = (
            ("extradrey-cross-speed-coverage", "2026-12-11-01-coverage", "negative / drop (historical)", False),
            ("extradrey-exposure-baseline", "2026-12-11-01-time-only", "positive / advance (historical)", True),
        )
        claims = research.verified_claim_ids(research.ROOT)
        for hypothesis, run, decision, ready in cases:
            with self.subTest(run=run):
                folder = research.ROOT / "experiments" / hypothesis / "runs" / run
                self.assertEqual(research.check_attempt(research.ROOT, hypothesis, folder, claims)[:2],
                                 (decision, ready))


class IndependentValidationTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.run_id = "2026-12-11-01-control"
        self.hypothesis_id = "synthetic-control"
        self.folder = self.root / "experiments" / self.hypothesis_id / "runs" / self.run_id
        self.folder.mkdir(parents=True)
        (self.root / "knowledge").mkdir()
        (self.root / "knowledge/CLAIMS.md").write_text("# Claims\n", encoding="utf-8")
        (self.root / "evidence.txt").write_text("Frozen synthetic control\n", encoding="utf-8")
        self.git("init", "-q", "--object-format=sha1")
        self.git("config", "--local", "user.name", "Research fixture")
        self.git("config", "--local", "user.email", "fixture@example.invalid")
        self.git("config", "--local", "core.hooksPath", ".git/disabled-test-hooks")
        self.commit("baseline", "knowledge/CLAIMS.md", "evidence.txt")
        self.resources = {
            "software": "Python standard library",
            "access": "Synthetic input",
            "compute": "One CPU",
            "implementation": "Reuse arithmetic",
        }
        self.plan = {
            "hypothesis_id": self.hypothesis_id,
            "run_id": self.run_id,
            "origin": "prospective",
            "mode": "synthetic",
            "data_access": "synthetic",
            "input_provenance": "Simulated paired samples",
            "command": "Evaluate the synthetic fixture",
            "baseline": "evidence.txt",
            "comparator": "Hold fixture conditions constant",
            "independent_unit": "Synthetic insert",
            "metric": "Paired MAE gain (mm)",
            "positive_if": "Gain clears the positive threshold",
            "negative_if": "Gain clears the negative threshold",
            "validity_checks": "Use shared observations",
            "proposed_by": "Proposer",
            "method_basis": "Arithmetic check of a synthetic control",
            "literature": [],
            "resources": self.resources,
            "criterion": {
                "type": "numeric", "metric": "MAE gain", "unit": "mm",
                "direction": "higher", "positive": 0.10, "negative": 0.02,
            },
        }
        self.design = {
            "reviewer": "Design reviewer",
            "mode": "independent-loop",
            "status": "approved",
            "plan_sha256": research.fingerprint(self.plan),
            "method": "Inspect the frozen plan",
            "evidence": ["evidence.txt"],
            "checks": {
                "problem": "Scope is arithmetic",
                "method": "Paired observations",
                "criteria": "A threshold gap is specified",
                "resources": "CPU and fixtures available",
            },
        }
        self.write("plan.json", self.plan)

    def git(self, *args):
        result = research.git(self.root, *args)
        self.assertEqual(result.returncode, 0, f"git {' '.join(args)}: {result.stderr}")
        return result.stdout.strip()

    def commit(self, message, *paths):
        self.git("add", "--", *paths)
        self.git("commit", "-q", "--no-gpg-sign", "-m", message)
        return self.git("rev-parse", "HEAD")

    def write(self, name, content):
        if isinstance(content, dict):
            content = json.dumps(content)
        path = self.folder / name
        path.write_text(content, encoding="utf-8", newline="\n")
        return path.relative_to(self.root).as_posix()

    def check(self):
        return research.check_attempt(self.root, self.hypothesis_id, self.folder, set())

    def preflight(self, output):
        path = (self.folder / "plan.json").relative_to(self.root).as_posix()
        with patch.object(research, "ROOT", self.root), patch("sys.argv", ["research.py", "preflight", path]):
            with redirect_stdout(output), redirect_stderr(output):
                research.main()

    def commit_design(self):
        return self.commit("freeze test", self.write("plan.json", self.plan),
                           self.write("design-review.json", self.design))

    def write_result(self, design_commit):
        self.result = {
            "executor": "Executor",
            "design_commit": design_commit,
            "plan_sha256": research.fingerprint(self.plan),
            "resources_used": self.resources,
            "outcome": "positive",
            "decision": "advance",
            "summary": "Observed gain of 0.14 mm",
            "limitations": "Simulated measurements only",
            "next_action": "Repeat with independent inputs",
            "ready": True,
            "artifacts": ["evidence.txt"],
            "claims": [],
            "metrics": [{"name": "MAE gain", "unit": "mm", "value": 0.14}],
            "usage": [{"stage": "test", "source": "unavailable"}],
        }
        self.report = (
            "## Scope and provenance\nSynthetic paired control.\n"
            "## Method and quality checks\nCheck the shared scored rows.\n"
            "## Results\nMAE gain was 0.14 mm.\n"
            "## Decision and next action\nRepeat with independent inputs.\n"
        )
        return self.write("result.json", self.result), self.write("REPORT.md", self.report)

    def write_review(self, result_commit, **overrides):
        review = {
            "reviewer": "Result reviewer",
            "mode": "manual",
            "status": "approved",
            "conclusion": "positive",
            "result_sha256": research.fingerprint(self.result),
            "result_commit": result_commit,
            "method": "Reproduce arithmetic",
            "next_action": "Review in a separate scope",
            "evidence": ["evidence.txt"],
            "checks": {
                "provenance": "Checked Git snapshots",
                "reproduction": "Checked the paired metric",
                "criteria": "Applied the frozen thresholds",
                "limitations": "Synthetic result only",
            },
            "interval": {"lower": 0.11, "upper": 0.17, "basis": "Fixture sensitivity bounds"},
        }
        return self.write("result-review.json", {**review, **overrides})

    def test_queue_gate_requires_committed_review_and_matching_run(self):
        import research_queue

        item = {"hypothesis_id": self.hypothesis_id}
        lock = {"run_path": self.folder.relative_to(self.root).as_posix()}
        files = self.write_result(self.commit_design())
        result_commit = self.commit("provisional result", *files)
        review_path = self.write_review(result_commit)
        with self.assertRaisesRegex(ValueError, "committed independent evidence"):
            research_queue.completion_evidence(self.root, item, lock)
        self.commit("independent review", review_path)
        result, _ = research_queue.completion_evidence(self.root, item, lock)
        self.assertEqual(result["decision"], "advance")
        with self.assertRaisesRegex(ValueError, "does not belong"):
            research_queue.completion_evidence(self.root, {"hypothesis_id": "other"}, lock)

    def test_reviewed_attempt_follows_git_order(self):
        self.assertEqual(self.check()[:2], ("awaiting design review", False))
        self.write("design-review.json", self.design)
        self.assertEqual(self.check()[:2], ("approved design awaiting commit", False))
        output = io.StringIO()
        with self.assertRaises(SystemExit) as blocked:
            self.preflight(output)
        self.assertEqual(blocked.exception.code, 1)
        self.assertIn("approved design awaiting commit", output.getvalue())

        design_commit = self.commit_design()
        output = io.StringIO()
        self.preflight(output)
        self.assertEqual(output.getvalue().strip(), design_commit)
        files = self.write_result(design_commit)
        self.assertEqual(self.check()[:2], ("awaiting result review", False))
        self.write_review(design_commit)
        with self.assertRaisesRegex(ValueError, "result.json missing from"):
            self.check()

        result_commit = self.commit("provisional result", *files)
        review_path = self.write_review(result_commit)
        self.assertEqual(self.check()[:2], ("result review awaiting commit", False))
        self.commit("review result", review_path)
        self.assertEqual(self.check(), ("positive / advance (reviewed)", True, "Review in a separate scope"))
        (self.root / "evidence.txt").write_text("An updated shared file for future runs\n", encoding="utf-8")
        self.commit("update shared file after review", "evidence.txt")
        self.assertEqual(self.check()[:2], ("positive / advance (reviewed)", True))
        self.write_review(result_commit, next_action="Change the approved handoff")
        self.assertEqual(self.check()[:2], ("result review awaiting commit", False))

    def test_preflight_checks_pinned_working_and_committed_execution_files(self):
        self.plan["execution_snapshot"] = {"commit": self.git("rev-parse", "HEAD"), "paths": ["evidence.txt"]}
        self.design["plan_sha256"] = research.fingerprint(self.plan)
        design_commit = self.commit_design()
        output = io.StringIO()
        self.preflight(output)
        self.assertEqual(output.getvalue().strip(), design_commit)

        (self.root / "evidence.txt").write_text("Changed after design review\n", encoding="utf-8")
        for message in ("execution files differ from the approved design checkout",
                        "execution file differs from the pinned revision: evidence.txt"):
            with self.subTest(message=message), self.assertRaises(SystemExit) as blocked:
                output = io.StringIO()
                self.preflight(output)
            self.assertEqual(blocked.exception.code, 1)
            self.assertIn(message, output.getvalue())
            if message.startswith("execution files"):
                self.commit("change execution file", "evidence.txt")
        self.assertEqual(self.check()[:2], ("execution snapshot on hold", False))

    def test_result_review_binds_artifacts_to_provisional_snapshot(self):
        design_commit = self.commit_design()
        result_path, report_path = self.write_result(design_commit)
        self.result["artifacts"] = ["uncommitted.txt"]
        self.write("result.json", self.result)
        (self.root / "uncommitted.txt").write_text("Artifact absent from the snapshot\n", encoding="utf-8")
        result_commit = self.commit("provisional result", result_path, report_path)
        self.write_review(result_commit)
        with self.assertRaisesRegex(ValueError, "uncommitted.txt missing from"):
            self.check()

    def test_completed_design_validates_execution_pins_after_refactor(self):
        (self.root / "compute.py").write_text("print(0.14)\n", encoding="utf-8")
        revision = self.commit("prepare execution input", "compute.py")
        self.plan["execution_snapshot"] = {"commit": revision, "paths": ["compute.py"]}
        self.design["plan_sha256"] = research.fingerprint(self.plan)
        design_commit = self.commit_design()
        result_commit = self.commit("provisional result", *self.write_result(design_commit))
        self.commit("review result", self.write_review(result_commit))
        self.git("mv", "compute.py", "compute_next.py")
        self.git("commit", "-q", "--no-gpg-sign", "-m", "rename an execution input for future runs")
        self.assertEqual(self.check()[:2], ("positive / advance (reviewed)", True))

    def test_disallow_result_when_design_needs_revision(self):
        self.design["status"] = "revise"
        head = self.commit_design()
        self.assertEqual(self.check()[:2], ("design needs revision", False))
        self.write_result(head)
        with self.assertRaisesRegex(ValueError, "results require an approved design"):
            self.check()

    def test_disallow_result_when_physical_approval_is_pending(self):
        self.plan.update(approval="pending", mode="physical", data_access="local-private")
        self.design["plan_sha256"] = research.fingerprint(self.plan)
        head = self.commit_design()
        self.assertEqual(self.check()[:2], ("awaiting approval", False))
        self.write_result(head)
        with self.assertRaisesRegex(ValueError, "local access approval is pending"):
            self.check()

    def test_disallow_self_review(self):
        own_design = {**self.design, "reviewer": "  PROPOSER "}
        self.write("design-review.json", own_design)
        with self.assertRaisesRegex(ValueError, "cannot self-review"):
            self.check()

        design_commit = self.commit_design()
        result_commit = self.commit("provisional result", *self.write_result(design_commit))
        for reviewer in (" PROPOSER", "executor "):
            with self.subTest(reviewer=reviewer):
                self.write_review(result_commit, reviewer=reviewer)
                with self.assertRaisesRegex(ValueError, "cannot self-review"):
                    self.check()

    def test_interval_crossing_threshold_stays_unapproved(self):
        design_commit = self.commit_design()
        result_commit = self.commit("provisional result", *self.write_result(design_commit))
        self.write_review(result_commit, interval={"lower": 0.09, "upper": 0.17, "basis": "Crosses 0.10 mm"})
        with self.assertRaisesRegex(ValueError, "interval does not clear the frozen threshold"):
            self.check()
        review = self.write_review(result_commit, status="inconclusive", conclusion="inconclusive", interval=None)
        self.commit("inconclusive review", review)
        self.assertEqual(self.check()[:2], ("result review: inconclusive", False))

    def test_disallow_rebinding_to_an_altered_design(self):
        design_commit = self.commit_design()
        self.plan["command"] = "Run a different synthetic test"
        self.design["plan_sha256"] = research.fingerprint(self.plan)
        self.write("plan.json", self.plan)
        self.write("design-review.json", self.design)
        self.write_result(design_commit)
        with self.assertRaisesRegex(ValueError, "plan.json differs from the reviewed snapshot"):
            self.check()

    def test_disallow_altered_report(self):
        design_commit = self.commit_design()
        result_commit = self.commit("provisional result", *self.write_result(design_commit))
        self.write_review(result_commit)
        self.write("REPORT.md", self.report.replace("0.14 mm", "0.40 mm"))
        with self.assertRaisesRegex(ValueError, "REPORT.md differs from the reviewed snapshot"):
            self.check()

    def test_disallow_result_and_review_in_same_snapshot(self):
        design_commit = self.commit_design()
        files = self.write_result(design_commit)
        review_path = self.write_review(design_commit)
        invalid_result_commit = self.commit("result and review together", *files, review_path)
        self.write_review(invalid_result_commit)
        with self.assertRaisesRegex(ValueError, "result commit already contains a result review"):
            self.check()


if __name__ == "__main__":
    unittest.main()
