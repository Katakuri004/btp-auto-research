# Parallel hypothesis queue

A circular queue that lets several agents — Claude, Codex or any other model — work on
different hypotheses at the same time without duplicating work or leaving a task half finished.

> [!TIP]
> **New here? Read the [parallel queue guide](../docs/parallel-queue-guide.md).** It explains the
> problem, the locking model, recovery behaviour and a full working session in one document.
> Build a shareable PDF with:
> `pandoc docs/parallel-queue-guide.md -o docs/parallel-queue-guide.pdf --pdf-engine=pdflatex --toc`

**The lock is the push.** Two agents cannot both fast-forward the shared branch from the same
parent commit. A successful push *is* the mutual exclusion; a rejected push means another agent
won the race, so the claim loop re-syncs and takes the next free item. No lock server is needed.

## How a session works

```mermaid
flowchart TD
    GEN["Generator agent<br/>queue generate"] -->|append to ring| Q

    subgraph REPO["GitHub main"]
        Q["QUEUE.json<br/>ring + cursor + dispatch_mode"]
        L["locks/*.json"]
        D["dead-letter/*.json"]
        A["audit/*.json"]
    end

    REPO -.->|git pull| A1["Agent A · Claude"]
    REPO -.->|git pull| A2["Agent B · Codex"]
    REPO -.->|git pull| A3["Agent C · other"]

    A1 --> CAS{"atomic push"}
    A2 --> CAS
    A3 --> CAS
    CAS -->|accepted| WIN["LOCK HELD → do the research"]
    CAS -->|rejected| LOSE["re-sync, take the next item"]
    LOSE --> CAS
    WIN --> WORK["plan → design-review →<br/>run → result → result-review"]
    WORK --> DONE["queue complete"]
    DONE --> REPO
```

## Item lifecycle

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> claimed: claim (push wins)
    claimed --> done: complete (reviewed evidence)
    claimed --> queued: release / lease expiry
    claimed --> dead: max attempts reached
    dead --> queued: requeue (human)
    done --> [*]
```

The lock carries its own `state` (`claimed` → `designed` → `executed` → `reviewed`) which each
agent advances with `heartbeat --state`, so anyone can see how far a task has progressed.

## Commands

```text
python scripts/research.py queue list                 # ring, cursor and live locks
python scripts/research.py queue next                 # what would be claimed, without locking
python scripts/research.py queue generate --agent <id> --title "..." --topic M16 [--priority N]
python scripts/research.py queue claim    --agent <id>
python scripts/research.py queue heartbeat <q-id> --agent <id> [--state designed] [--run-path ...]
python scripts/research.py queue release  <q-id> --agent <id> --reason blocked --note "..."
python scripts/research.py queue complete <q-id> --agent <id>
python scripts/research.py queue reap                 # expire stale leases
python scripts/research.py queue dlq                  # dead-letter entries
python scripts/research.py queue requeue  <q-id> --agent <id>
python scripts/research.py queue verify               # invariants; also runs in CI
```

Every state-changing command re-fetches the shared branch first, then commits and pushes, so the
remote never holds a stale lock. Add `--offline` to rehearse locally without touching the remote.
Use `--branch` if the queue does not live on `main`.

## Agent prompt

```text
Continue the work left by the previous agent. Follow AGENTS.md.
Read knowledge/STATE.md and the last three entries in knowledge/LOG.md.
Run: python scripts/research.py queue claim --agent <your-stable-id>
If you get a lock, work only on that queue item and follow the normal
two-review workflow in docs/independent-validation.md.
Call queue heartbeat --state as you progress, and set --run-path once
the run folder exists. If you are blocked, run queue release with a reason
rather than leaving the lock held. Finish with queue complete, the project
checks and a session handoff.
```

## Dispatch modes

Set `dispatch_mode` in `QUEUE.json`. The locking, lease and dead-letter machinery is identical
in every mode; only the choice of *which* item is handed out changes.

| Mode | Behaviour |
|---|---|
| `ring` (default) | Cursor advances on every claim. Agents never wait. In-flight items are skipped. |
| `window` | As `ring`, but at most `max_in_flight` locks exist at once. |
| `strict` | Agents may claim ahead, but item N cannot be completed until all earlier items are done. |
| `priority` | Always hands out the lowest `priority` number; ring position is only a tiebreaker. |

## Safety properties

- **No duplicates.** A claim only counts once the push is accepted. The loser never holds a lock.
- **No stale locks.** Every lease has `expires_at`. `queue reap` returns expired work to the ring,
  and `queue verify` fails CI if an expired lock reaches the shared branch.
- **No half-finished work.** `queue complete` refuses unless `plan.json`, `design-review.json`,
  `result.json`, `REPORT.md` and an approved or inconclusive `result-review.json` all exist and the
  review fingerprint matches the result.
- **No silent takeovers.** Releasing another agent's lock needs `--force` and is written to `audit/`.
- **Poison tasks are contained.** After `max_attempts` an item moves to `dead-letter/` with a reason
  and `needs_human: true`, instead of cycling forever.
- **Conflict-free records.** One file per lock and per audit event, so concurrent pushes never collide.

## Relationship to the research workflow

The queue replaces only the *assignment* step that `docs/research-workflow.md` gives to a human
integrator. Hypothesis registration, the two independent reviews, preservation of negative results,
privacy of `data/` and the evidence ledgers are all unchanged. Lock files push straight to the shared
branch because they are tiny and conflict-free; research artifacts still travel on a branch or pull
request so review happens exactly as before.
