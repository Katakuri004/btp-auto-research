---
title: "Parallel Hypothesis Queue"
subtitle: "Running several research agents on one repository without duplicated or half-finished work"
date: "13 December 2026"
---

# The problem

Several teammates run AI agents --- Claude, Codex, or any other model --- against this
repository at the same time. Each agent picks a hypothesis, does the literature review,
designs a test, runs it, and records the result.

Without coordination this breaks in three ways:

1. **Duplicated work.** Two agents pick the same hypothesis and unknowingly repeat
   each other's literature review and experiment.
2. **Half-finished work.** An agent claims a task, gets partway, then stops. Nobody
   else knows the task was started, or how far it got.
3. **Invisible blockers.** An agent hits a missing approval or dataset and simply
   stops. The blocker is never recorded, so the next person rediscovers it.

The repository already had a rule for this. `docs/research-workflow.md` says a human
*integrator* assigns each contributor an exclusive hypothesis and a clean base commit.
That works, but it requires a person to be available before anyone can start.

**This system automates the integrator's assignment role, and nothing else.**

# The core idea: the lock is the push

The natural instinct is to build a lock server. That would mean another service to run,
another thing to fail, and another credential to share.

It is unnecessary, because **Git already provides atomic locking.**

Git refuses to let two clients fast-forward the same branch from the same parent commit.
One succeeds; the other is rejected with a non-fast-forward error. That is a
compare-and-swap operation, which is exactly what a lock needs.

So claiming a hypothesis means pushing a small lock file to `main`:

- Push **accepted** -- you own that hypothesis. Nobody else can take it.
- Push **rejected** -- someone beat you. Re-sync and take the next free item.

No lock server. No polling. No race condition.

## Why a stale clone cannot cause a double-claim

This is the part that makes it safe rather than merely convenient.

Every claim **re-fetches and hard-resets to `origin` before writing anything**. An agent
working from a week-old clone cannot produce a valid lock, because its push would be built
on an old parent commit, and Git rejects it. The agent is then forced to re-sync and try
again against current state.

In other words: a stale read cannot become a stale lock. The failure mode is structurally
impossible, not merely unlikely.

# What a session looks like

A teammate does this:

```
git pull
```

Then pastes the starter prompt into their agent. The agent runs:

```
python scripts/research.py queue claim --agent claude-alice
```

And receives either a lock:

```
LOCK HELD q-0001 by claude-alice
  title: Screen spindle power and current telemetry
  lease expires 2026-12-13T20:00:34Z (attempt 1)
```

or a clear statement that nothing is available. If it gets a lock, it works **only** on
that hypothesis, following the normal two-review research protocol. When finished:

```
python scripts/research.py queue complete q-0001 --agent claude-alice
```

Three agents can do this simultaneously and will receive three different hypotheses.

# The ring and the cursor

Hypotheses live in a **circular queue** in `queue/QUEUE.json`: an ordered list plus a
cursor marking where to look next.

A generator agent appends new hypotheses to the ring. Each claim hands out the next free
item and advances the cursor, wrapping around at the end. Items already in flight are
skipped. Completed items stay in the ring with their recorded outcome, so the history of
what was tried is never lost.

## Dispatch modes

The *selection rule* is configurable, set by `dispatch_mode` in `QUEUE.json`. The locking,
lease and recovery machinery is identical in all four modes.

| Mode | Behaviour |
|------|-----------|
| `ring` (default) | Cursor advances on every claim. Agents never wait. In-flight items are skipped. |
| `window` | As `ring`, but at most `max_in_flight` locks exist at once, so the ring cannot run far ahead of finished work. |
| `strict` | Agents may claim ahead, but item N cannot be *completed* until items 1..N-1 are done. Keeps the evidence ledger strictly sequential. |
| `priority` | Always hands out the lowest `priority` number, using ring position only as a tiebreaker. |

Switching mode is a one-field edit. No code change is required, and all four modes are
covered by tests.

# Preventing half-finished work

A lock is not just an on/off flag. It carries a **state** that advances with the research
protocol: `claimed`, then `designed`, then `executed`, then `reviewed`. Agents advance it
with `queue heartbeat --state`, so anyone inspecting the queue can see how far a task has
actually progressed.

Completion is **gated, not asserted.** `queue complete` refuses unless:

- all five protocol files exist: `plan.json`, `design-review.json`, `result.json`,
  `REPORT.md`, `result-review.json`
- the independent result review is `approved` or `inconclusive`
- the review's recorded fingerprint matches the actual result bytes

An agent cannot mark work done simply by claiming it is done. The evidence must exist on
disk and be internally consistent.

# Recovery: leases, reaping and the dead-letter queue

## Leases stop abandoned work from blocking the queue

Every lock carries an `expires_at` timestamp, four hours by default. A working agent
renews it with `queue heartbeat`. If an agent crashes, loses its network, or is simply
closed, the lease expires.

`queue reap` --- which any agent runs automatically during a claim --- returns expired work
to the ring so somebody else can pick it up. The attempt is recorded, not erased.

## Repeated failures are contained, not retried forever

If an item fails repeatedly, retrying it forever would waste every agent that touches it.
After `max_attempts` (default 3) the item moves to a **dead-letter queue** at
`queue/dead-letter/`, recording the reason, the attempt count, the last agent, and
`needs_human: true`.

It stops circulating, and a human decides what to do. `queue requeue` returns it to the
ring with the counter reset.

## Blocked work releases cleanly

This matters for this project specifically: **most of the 19 registered hypotheses are
currently blocked** awaiting lab access, supervisor approval, or datasets.

An agent that discovers a blocker runs:

```
python scripts/research.py queue release q-0002 --reason blocked \
    --note "needs lab telemetry" --agent codex-bob
```

The item returns to the ring with the blocker recorded. The queue does not jam, and the
reason is visible to everyone.

# Safety properties

| Property | How it is enforced |
|----------|--------------------|
| No duplicate assignment | A claim counts only when the push is accepted. The loser never holds a lock. |
| No stale locks | Every lease has `expires_at`; `queue reap` returns expired work; CI fails if an expired lock reaches `main`. |
| No stale reads | Every claim hard-resets to `origin` first, so a lock built on an old parent is rejected. |
| No half-finished work | `queue complete` requires all five protocol files and a matching review fingerprint. |
| No silent takeovers | Releasing another agent's lock requires `--force` and is written to the audit log. |
| Poison tasks contained | After `max_attempts` an item moves to the dead-letter queue with a reason. |
| No merge conflicts | One file per lock and per audit event, so concurrent pushes never collide. |

# What this does not change

The research protocol is untouched:

- Both independent reviews are still required.
- Negative, invalid and blocked results are still preserved.
- `data/` still never leaves the local machine.
- Hypothesis registration and the evidence ledgers are unchanged.

Lock files push **straight to `main`** because they are tiny and conflict-free, which is
what makes locking instant. Research artifacts still travel on a **branch or pull request**,
so review happens exactly as before. Locks move at push speed; science still moves at
review speed.

# Command reference

```
python scripts/research.py queue list       # ring, cursor and live locks
python scripts/research.py queue next       # what would be claimed, without locking
python scripts/research.py queue generate --agent <id> --title "..." --topic M16
python scripts/research.py queue claim    --agent <id>
python scripts/research.py queue heartbeat <q-id> --agent <id> [--state designed]
python scripts/research.py queue release  <q-id> --agent <id> --reason blocked
python scripts/research.py queue complete <q-id> --agent <id>
python scripts/research.py queue reap       # expire stale leases
python scripts/research.py queue dlq        # dead-letter entries
python scripts/research.py queue requeue  <q-id> --agent <id>
python scripts/research.py queue verify     # invariants; also runs in CI
```

Add `--offline` to rehearse locally without touching the remote. Use `--branch` if the
queue does not live on `main`.

## Starter prompt for a teammate's agent

```
Continue the work left by the previous agent. Follow AGENTS.md.
Read knowledge/STATE.md and the last three entries in knowledge/LOG.md.
Run: python scripts/research.py queue claim --agent <your-stable-id>
If you get a lock, work only on that queue item and follow the normal
two-review workflow in docs/independent-validation.md.
Call queue heartbeat --state as you progress, and set --run-path once
the run folder exists. If you are blocked, run queue release with a
reason rather than leaving the lock held. Finish with queue complete,
the project checks and a session handoff.
```

# Implementation and verification

The implementation is deliberately small and dependency-free:

| File | Purpose |
|------|---------|
| `scripts/research_queue.py` | Queue, locks, leases, dead-letter. Python standard library only. |
| `scripts/test_research_queue.py` | 16 tests: concurrency, all four dispatch modes, lease expiry, dead-letter, validation. |
| `scripts/research.py` | Five added lines delegating the `queue` subcommand. Nothing else changed. |
| `.github/workflows/research-validation.yml` | Added a `queue verify` job alongside the existing checks. |
| `queue/` | `QUEUE.json`, `locks/`, `dead-letter/`, `audit/`. |

## Tested behaviour

The system was exercised with four simulated agents against real repository data:

- **No duplicate assignment.** Four agents received four distinct hypotheses, with the
  cursor advancing correctly.
- **Lock theft blocked.** An agent attempting to release another's lock was refused:
  `q-0001 is locked by claude-alice; use --force`.
- **Completion gate works.** A bare `complete` was refused; the same command passed only
  after pointing at a genuinely reviewed run, reading its real `result.json`.
- **Stale lock caught by CI.** A hand-expired lease caused `queue verify` to fail, and
  `queue reap` returned the item to the ring.
- **Blocked release works,** and the attempt counter correctly incremented on re-claim.

Current status: `research.py check` passes 19/19 hypotheses, `queue verify` passes, and
the full suite runs **43 tests, all passing** (27 pre-existing, 16 new).
