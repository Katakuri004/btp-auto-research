"""Offline tests for the circular hypothesis queue, leases and dead-letter path."""

from datetime import timedelta
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import research_queue as rq


def item(queue_id, *, state="queued", priority=50, attempts=0, topic="M01"):
    return {
        "id": queue_id,
        "title": f"title {queue_id}",
        "topic": topic,
        "hypothesis_id": None,
        "priority": priority,
        "state": state,
        "attempts": attempts,
        "created_at": "2026-12-13T00:00:00Z",
        "created_by": "generator-bot",
    }


def config(mode="ring", items=(), cursor=0, **overrides):
    value = rq.default_config()
    value["dispatch_mode"] = mode
    value["items"] = [dict(entry) for entry in items]
    value["cursor"] = cursor
    value.update(overrides)
    return value


def lock(queue_id, agent, *, minutes=60, state="claimed", attempt=1):
    start = rq.now()
    return {
        "queue_id": queue_id,
        "agent_id": agent,
        "state": state,
        "attempt": attempt,
        "claimed_at": rq.stamp(start),
        "heartbeat_at": rq.stamp(start),
        "expires_at": rq.stamp(start + timedelta(minutes=minutes)),
        "lease_seconds": rq.DEFAULT_LEASE_SECONDS,
        "run_path": None,
        "hypothesis_id": None,
    }


class Selection(unittest.TestCase):
    def test_ring_hands_distinct_items_to_each_agent(self):
        state = config(items=[item("q-0001"), item("q-0002"), item("q-0003")])
        locks = {}
        first = rq.select(state, locks)
        self.assertEqual(state["items"][first]["id"], "q-0001")
        state["items"][first]["state"] = "claimed"
        locks["q-0001"] = lock("q-0001", "claude-alice")
        state["cursor"] = 1
        second = rq.select(state, locks)
        self.assertEqual(state["items"][second]["id"], "q-0002")

    def test_ring_skips_live_locks_and_wraps(self):
        state = config(items=[item("q-0001", state="claimed"), item("q-0002", state="done"), item("q-0003")])
        locks = {"q-0001": lock("q-0001", "codex-bob")}
        self.assertEqual(state["items"][rq.select(state, locks)]["id"], "q-0003")

    def test_window_mode_blocks_beyond_max_in_flight(self):
        state = config("window", [item(f"q-000{n}") for n in range(1, 5)], max_in_flight=2)
        state["items"][0]["state"] = state["items"][1]["state"] = "claimed"
        locks = {"q-0001": lock("q-0001", "a"), "q-0002": lock("q-0002", "b")}
        self.assertIsNone(rq.select(state, locks))

    def test_priority_mode_ignores_ring_position(self):
        state = config("priority", [item("q-0001", priority=90), item("q-0002", priority=5)])
        self.assertEqual(state["items"][rq.select(state, {})]["id"], "q-0002")

    def test_expired_lock_is_claimable_again(self):
        state = config(items=[item("q-0001")])
        locks = {"q-0001": lock("q-0001", "ghost", minutes=-5)}
        self.assertEqual(state["items"][rq.select(state, locks)]["id"], "q-0001")

    def test_empty_and_exhausted_rings_return_none(self):
        self.assertIsNone(rq.select(config(), {}))
        self.assertIsNone(rq.select(config(items=[item("q-0001", state="done")]), {}))

    def test_strict_mode_reports_unfinished_predecessors(self):
        state = config("strict", [item("q-0001"), item("q-0002", state="done"), item("q-0003")])
        self.assertEqual(rq.blocking_predecessors(state, 2), ["q-0001"])
        self.assertEqual(rq.blocking_predecessors(state, 0), [])


class Validation(unittest.TestCase):
    def test_cursor_must_stay_inside_the_ring(self):
        with self.assertRaises(ValueError):
            rq.check_config(config(items=[item("q-0001")], cursor=7))

    def test_duplicate_queue_ids_are_rejected(self):
        with self.assertRaises(ValueError):
            rq.check_config(config(items=[item("q-0001"), item("q-0001")]))

    def test_unknown_dispatch_mode_is_rejected(self):
        with self.assertRaises(ValueError):
            rq.check_config(config("round-robin"))

    def test_lock_rejects_private_run_path(self):
        bad = lock("q-0001", "claude-alice")
        bad["run_path"] = "data/secret/run"
        with self.assertRaises(ValueError):
            rq.check_lock(bad)

    def test_lock_rejects_unknown_state(self):
        bad = lock("q-0001", "claude-alice")
        bad["state"] = "finished"
        with self.assertRaises(ValueError):
            rq.check_lock(bad)

    def test_next_queue_id_increments(self):
        self.assertEqual(rq.next_queue_id([]), "q-0001")
        self.assertEqual(rq.next_queue_id([item("q-0001"), item("q-0009")]), "q-0010")


class Reaping(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "queue" / "locks").mkdir(parents=True)
        self.addCleanup(self.temp.cleanup)

    def test_expired_lease_returns_to_the_ring(self):
        state = config(items=[item("q-0001", state="claimed", attempts=1)], max_attempts=3)
        locks = {"q-0001": lock("q-0001", "ghost", minutes=-1)}
        events = rq.reap(self.root, state, locks)
        self.assertEqual(state["items"][0]["state"], "queued")
        self.assertEqual(locks, {})
        self.assertEqual(events[0]["action"], "reap")

    def test_exhausted_attempts_move_to_dead_letter(self):
        state = config(items=[item("q-0001", state="claimed", attempts=3)], max_attempts=3)
        locks = {"q-0001": lock("q-0001", "ghost", minutes=-1, attempt=3)}
        events = rq.reap(self.root, state, locks)
        self.assertEqual(state["items"][0]["state"], "dead")
        self.assertEqual(events[0]["action"], "dead-letter")
        entry = json.loads(rq.dead_path(self.root, "q-0001").read_text(encoding="utf-8"))
        self.assertTrue(entry["needs_human"])
        self.assertIn("reason", entry)

    def test_live_lease_is_untouched(self):
        state = config(items=[item("q-0001", state="claimed", attempts=1)])
        locks = {"q-0001": lock("q-0001", "claude-alice", minutes=30)}
        self.assertEqual(rq.reap(self.root, state, locks), [])
        self.assertEqual(state["items"][0]["state"], "claimed")
        self.assertIn("q-0001", locks)


if __name__ == "__main__":
    unittest.main()
