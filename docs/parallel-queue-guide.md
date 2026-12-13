---
title: "Parallel Hypothesis Queue"
subtitle: "From a mechanical question to an independently reviewed turning experiment"
date: "14 December 2026"
---

# Working together

A **designer** looks for an unanswered question in the proposal and publishes a small batch of testable ideas. A **worker** reserves one hypothesis. A different **reviewer** checks the design before the test and the result afterwards. The **integrator** merges the complete history and updates the shared ledgers. Several workers can run in parallel. An author or executor cannot independently review their own work.

The queue coordinates assignments on one shared branch. The experiment record and [two reviews](independent-validation.md) determine what the evidence supports.

## Prepare two checkouts

Use a full Git history, Python 3.10+ and a unique lowercase ID per active agent, such as `codex-asha-1`. For team work, all queue clients need the same writable `origin` and branch. A personal fork has an independent ring. With read-only access, prepare a draft or review in a branch and let an authorized teammate publish.

Keep a clean clone on `main` for queue commands. Conduct research in a separate clone or assigned worktree. This lets the first clone renew a lease while the second has uncommitted experiment files. A simple two-clone setup from a parent directory is shown below. Reuse existing clones where possible.

```sh
git clone https://github.com/Katakuri004/btp-auto-research.git turning-queue
git clone https://github.com/Katakuri004/btp-auto-research.git turning-work
```

## Create work

Follow [hypothesis design](hypothesis-design.md). Explore the topic map, compare prior attempts and record the closest evidence, competing mechanism, control, rejection condition and decision. The title-only command prints a draft. A full batch is previewed by default. Use a fresh draft path outside the queue checkout.

```sh
python scripts/research.py queue ideas --count 3
python scripts/research.py queue ideas --count 3 --template > ../ideas.json
```

Edit the JSON and remove weak ideas. Use UTF-8. In Windows PowerShell 5.1 use `Set-Content -Encoding utf8` for file output.

```sh
python scripts/research.py queue generate --agent designer-lee --from-file ../ideas.json
python scripts/research.py queue generate --agent designer-lee --from-file ../ideas.json --publish
```

Publication adds each hypothesis file, queue item and audit record in one push. A competing publication triggers another check of IDs and titles against the new tip. Each item is ready for desk **design**. Approval to execute is separate.

# What a worker session looks like

Read `AGENTS.md`, `knowledge/STATE.md` and the three latest log entries. In the queue clone run the following commands. Use your own ID. The queue numbers and paths below illustrate a session.

```sh
git pull --ff-only
python scripts/research.py status
python scripts/research.py queue list
python scripts/research.py queue next
python scripts/research.py queue claim --agent codex-asha-1
```

Only an online **LOCK HELD** response grants a lease. Use the returned number and hypothesis ID. If the command reports no work, inspect existing locks and the [design workflow](hypothesis-design.md). An offline rehearsal cannot grant a shared lease. Never push practice commits.

Example for a worker who actually received `q-0001` and `order-mode-crossing`. In the research checkout start from the published claim. Check for existing attempts or an outstanding branch from the previous owner before allocating a fresh run number.

```sh
git fetch origin main
git switch -c codex/q-0001-order-mode origin/main
```

1. Read the registered hypothesis, its cited evidence and prior attempts. Reserve a unique dated run folder. Keep shared log edits with the integrator. Put the run ID, branch, base, changes, rerun command and blockers in your handoff.
2. Freeze the plan and code. Commit independent design approval, run preflight and keep the full design SHA. Use the queue clone to set the intended run path. It may still exist only on the work branch.
3. Execute only the approved test. Commit results and report. Obtain independent reproduction or inspection and commit the result review. Preserve negative and inconclusive work. Use the project checks on the research branch.
4. Merge the reviewed branch into the shared branch **with its commit history**. Squashing or rebasing commits cited by a review breaks its SHA references. The integrator checks the merge, ledgers, scope and access permissions. Complete only after the evidence is on the shared branch.

Run each command below in the queue clone at the corresponding stage. Substitute the actual run path, q-ID and agent ID.

```sh
python scripts/research.py queue heartbeat q-0001 --agent codex-asha-1 --state designed --run-path experiments/order-mode-crossing/runs/2026-12-14-01-sweep
python scripts/research.py queue heartbeat q-0001 --agent codex-asha-1 --state executed
python scripts/research.py queue heartbeat q-0001 --agent codex-asha-1 --state reviewed
python scripts/research.py queue complete q-0001 --agent codex-asha-1
python scripts/research.py queue verify
python scripts/research.py check
```

The worker sets progress explicitly. The completion gate independently checks the run folder against the assigned hypothesis, the plan, both reviews, Git snapshots, report and artifacts. A provisional positive with an inconclusive review cannot appear as a positive queue result. One run can close only one task.

# The ring and the cursor

`queue/QUEUE.json` holds items, the next starting index and the scheduling policy. Completed entries stay visible. Only free, queued entries are selectable.

| Mode | Selection and completion |
|---|---|
| `ring` (default) | Move the cursor past each claim, wrapping around and skipping unavailable items. No concurrent cap. |
| `window` | Follow the ring up to `max_in_flight` live locks (default three). |
| `strict` | Claim ahead, but complete only after earlier entries are done or dead. |
| `priority` | Choose the smallest priority number and break ties by list position. |

## Why concurrent updates are safe

All online changes fetch and fast-forward a clean checkout. A wrong branch, local changes or unpublished commits stop the operation. Save your work or use another checkout. The queue builds its commit in a disposable local clone. A normal push updates the remote only if Git accepts the history.

Two workers can read the same item. Only one divergent push can advance the same tip. Claims and batch submissions can retry a confirmed competing push. A failed heartbeat, release or completion requires a fresh check. If the network response is ambiguous, inspect the remote before retrying. A lost reply may mean the change already landed. Even with these checks, work branches can conflict if two people edit the same research files. Keep ownership separate.

## Recovery

- The default lease is four hours. Renew early using `queue heartbeat q-0001 --agent codex-asha-1`, including while waiting for a reviewer. If the lease expires, stop work and check who currently owns it. A claim reaps expired leases automatically.
- For a blocker, give a specific public reason and the next dependency. A failed attempt returns to the ring until the attempt limit (default three). Expiry or release at the limit puts the item in `queue/dead-letter/`. A human reviews the record before requeueing with a note. A forced release requires explicit coordination and records the previous owner.
- Keep private paths, data, licenses and credentials out of notes and proposals. The audit records on GitHub are shared. Retain unfinished work on its research branch and identify it to the integrator.

```sh
python scripts/research.py queue release q-0001 --agent codex-asha-1 --reason blocked --note "Waiting for an independent design review on the work branch"
python scripts/research.py queue reap --agent coordinator
python scripts/research.py queue dlq
python scripts/research.py queue requeue q-0001 --agent coordinator --note "Reviewer assigned"
```

# Implementation and verification

[Research CLI](../scripts/research.py) delegates to the [queue](../scripts/research_queue.py), [proposal checks](../scripts/hypothesis_intake.py) and [Git publisher](../scripts/queue_git.py). No external service beyond the shared Git remote is needed. [CI](../.github/workflows/research-validation.yml) validates the ledger and queue, then runs the offline tests.

The [multi-clone tests](../scripts/test_hypothesis_intake.py) force a competing push between a read and a write using local repositories. They test competing designers and workers, preserved unpublished history, rejected incomplete proposals and ownership. [Queue tests](../scripts/test_research_queue.py) exercise dispatch, expiry and recovery. [Ledger tests](../scripts/test_research.py) include the committed-review gate. Read [the handoff](../knowledge/STATE.md) for current counts.
