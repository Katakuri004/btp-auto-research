"""Exercise real Git pushes in disposable local clones. No network or live queue writes."""

import argparse
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import hypothesis_intake as intake
import queue_git
import research
import research_queue as rq
import research_progress as progress


def proposal(slug):
    return {**intake.template("M01"), "id": slug, "title": f"Does {slug} reduce error?",
            "mode": "synthetic", "evidence": ["C01"], "prediction": "Lower paired error",
            "mechanism": "Contact area changes force.", "closest_work": "C01 measures sensitivity.",
            "novelty_test": "Seek paired comparisons on the same insert.",
            "rival": "Sensor drift", "control": "Repeat at the same speed",
            "metric": "MAE per insert, mm", "falsifier": "Larger error at both speeds",
            "resources": "Synthetic traces, Python", "proposal_change": "Remove unnecessary passes",
            "next_action": "Register the comparison and its margin."}


def command(root, *args):
    parser = argparse.ArgumentParser()
    rq.add_parser(parser.add_subparsers())
    output = StringIO()
    with redirect_stdout(output):
        rq.run(parser.parse_args(["queue", *args]), root)
    return output.getvalue()


def identity(root):
    queue_git.checked(root, "config", "user.name", "Queue test")
    queue_git.checked(root, "config", "user.email", "queue@example.invalid")


class Intake(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.root = self.base / "alice"
        self.root.mkdir()
        self.batch = self.base / "batch.json"
        (self.root / "docs").mkdir()
        (self.root / "docs/pilot-protocol.md").touch()
        (self.root / "knowledge").mkdir()
        (self.root / "knowledge/MECHANICAL-TOPICS.md").write_text(
            "| **M01 · Cutting** | Cutting question | Screen C01 |\n", encoding="utf-8")
        (self.root / "knowledge/CLAIMS.md").write_text(
            "| C01 | Checked | VERIFIED-FULLTEXT | today |\n| C02 | Open | UNVERIFIED | today |\n",
            encoding="utf-8")
        rq.save_config(self.root, rq.default_config())
        self.fill(proposal("first"), proposal("second"))

    def fill(self, *items):
        self.batch.write_text(json.dumps(items), encoding="utf-8")

    def generate(self, *flags, root=None):
        return command(root or self.root, "generate", "--agent", "generator",
                       "--from-file", str(self.batch), *flags)

    def test_template_and_preview_are_read_only(self):
        self.assertIn("Cutting question", command(self.root, "ideas"))
        blank = json.loads(command(self.root, "ideas", "--template"))
        self.assertEqual(blank[0]["topic"], "M01")
        with self.assertRaises(ValueError):
            intake.validate(self.root, blank[0])
        self.assertIn("Preview only: 2", self.generate())
        self.assertFalse((self.root / "experiments").exists())
        self.assertFalse(rq.load_config(self.root)["items"])

    def test_invalid_tail_prevents_partial_batch(self):
        for change in ({"id": "first"}, {"title": "DOES FIRST REDUCE ERROR!"},
                       {"id": "../outside"}, {"topic": "M99"}, {"evidence": ["C02"]},
                       {"mode": "physical"}, {"baseline": "data/raw.txt"}, {"rival": "TODO"},
                       {"metric": ""}, {"resources": "data/pilot.csv"}, {"priority": True},
                       {"falsifier": "Lower paired error"}, {"extra": "unexpected"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.fill(proposal("first"), {**proposal("second"), **change})
                self.generate()
        self.assertFalse((self.root / "experiments").exists())

    def test_title_is_a_draft_and_agent_id_is_validated(self):
        args = ["generate", "--title", "Draft", "--topic", "M01", "--agent"]
        self.assertEqual(json.loads(command(self.root, *args, "alice"))[0]["title"], "Draft")
        with self.assertRaises(ValueError):
            command(self.root, *args, "../alice")
        self.assertFalse(rq.load_config(self.root)["items"])

    def git_fixture(self):
        git = queue_git.checked
        git(self.root, "init", "-q", "-b", "main")
        identity(self.root)
        git(self.root, "add", ".")
        git(self.root, "commit", "-qm", "initial")
        bare = self.base / "shared.git"
        git(self.root, "clone", "--bare", "-q", str(self.root), str(bare))
        git(self.root, "remote", "add", "origin", str(bare))
        bob = self.base / "bob"
        git(self.root, "clone", "-q", str(bare), str(bob))
        identity(bob)
        return bob

    def test_preserve_ahead_dirty_and_other_branches(self):
        self.git_fixture()
        git = queue_git.checked
        local = self.root / "local.txt"
        local.write_text("preserve this", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "local changes"):
            self.generate("--publish")
        git(self.root, "add", "local.txt")
        git(self.root, "commit", "-qm", "unpublished")
        head = git(self.root, "rev-parse", "HEAD")
        with self.assertRaisesRegex(ValueError, "unpublished"):
            self.generate("--publish")
        git(self.root, "switch", "-c", "codex/research")
        with self.assertRaisesRegex(ValueError, "separate clean checkout"):
            command(self.root, "claim", "--agent", "alice")
        self.assertEqual(head, git(self.root, "rev-parse", "HEAD"))
        self.assertEqual(local.read_text(), "preserve this")

    def test_two_agents_race_and_recover_without_shared_writes(self):
        bob = self.git_fixture()
        self.generate("--publish")
        self.assertEqual(research.inspect(self.root)[1], 0)
        with self.assertRaisesRegex(ValueError, "duplicate hypothesis"):
            self.generate("--publish", root=bob)
        # Force Bob to push after Alice's read but just before Alice's first push.
        original = rq.publish
        winners = []

        def race(*args, **kwargs):
            if not winners:
                winners.append("racing")
                winners.append(command(bob, "claim", "--agent", "bob"))
            return original(*args, **kwargs)

        with patch.object(rq, "publish", side_effect=race):
            alice = command(self.root, "claim", "--agent", "alice")
        self.assertIn("LOCK HELD q-0001", winners[-1])
        self.assertIn("LOCK HELD q-0002", alice)
        _, locks = rq.verify(self.root)
        self.assertEqual({k: v["agent_id"] for k, v in locks.items()},
                         {"q-0001": "bob", "q-0002": "alice"})
        with self.assertRaisesRegex(ValueError, "locked by bob"):
            command(self.root, "release", "q-0001", "--agent", "alice", "--reason", "abandon")
        with self.assertRaisesRegex(ValueError, "run-path"):
            command(bob, "complete", "q-0001", "--agent", "bob")
        command(bob, "heartbeat", "q-0001", "--agent", "bob", "--state", "designed")
        command(self.root, "release", "q-0002", "--agent", "alice", "--reason", "blocked",
                "--note", "Awaiting independent design review")
        config, locks = rq.verify(self.root)
        self.assertEqual(config["items"][1]["state"], "queued")
        self.assertEqual(locks["q-0001"]["state"], "designed")
        progress.refresh(self.root, check=True)
        page = queue_git.checked(self.root, "show", "HEAD:PROGRESS.md")
        self.assertIn("Design ready | bob", page)
        self.assertIn("Awaiting independent design review", page)
        self.assertIn("Last · alice", page)
        self.assertIn("1 waiting · 1 in progress", page)

    def test_registration_drift_and_exhausted_blockers(self):
        self.git_fixture()
        self.generate("--offline")
        config = rq.load_config(self.root)
        config["items"][0]["topic"] = "M07"
        rq.save_config(self.root, config)
        with self.assertRaisesRegex(ValueError, "disagree"):
            rq.verify(self.root)
        config["items"][0]["topic"] = "M01"
        config["max_attempts"] = 1
        rq.save_config(self.root, config)
        queue_git.checked(self.root, "commit", "-am", "limit retries")
        self.assertIn("OFFLINE ONLY", command(self.root, "claim", "--agent", "alice", "--offline"))
        command(self.root, "release", "q-0001", "--agent", "alice", "--reason", "blocked",
                "--note", "Awaiting access", "--offline")
        self.assertEqual(rq.verify(self.root)[0]["items"][0]["state"], "dead")

    def test_generators_revalidate_after_id_collision(self):
        bob = self.git_fixture()
        other = self.base / "other.json"
        other.write_text(json.dumps([proposal("third")]), encoding="utf-8")
        original = rq.publish
        calls = []

        def race(*args, **kwargs):
            if not calls:
                calls.append("first")
                command(bob, "generate", "--agent", "bob", "--from-file", str(other), "--publish")
            return original(*args, **kwargs)

        with patch.object(rq, "publish", side_effect=race):
            self.generate("--publish")
        config, _ = rq.verify(self.root)
        self.assertEqual([(x["id"], x["hypothesis_id"]) for x in config["items"]],
                         [("q-0001", "third"), ("q-0002", "first"), ("q-0003", "second")])
        self.assertEqual(len(list((self.root / "queue/audit").glob("*.json"))), 3)

    def test_incomplete_or_expired_lock_cannot_be_renewed(self):
        self.git_fixture()
        self.generate("--offline")
        command(self.root, "claim", "--agent", "alice", "--offline")
        with self.assertRaisesRegex(ValueError, "locked hypothesis"):
            command(self.root, "heartbeat", "q-0001", "--agent", "alice", "--offline",
                    "--run-path", "experiments/second/runs/2026-12-14-01-case")
        path = rq.lock_path(self.root, "q-0001")
        lock = research.record(path)
        lock["expires_at"] = "2001-01-01T00:00:00Z"
        rq.write_json(path, lock)
        with self.assertRaisesRegex(ValueError, "expired"):
            rq.held_lock(self.root, "q-0001", "alice")
