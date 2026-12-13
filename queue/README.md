# Parallel hypothesis queue

[Design new hypotheses](../docs/hypothesis-design.md) · [Run a team session](../docs/parallel-queue-guide.md) · [Validate a test](../docs/independent-validation.md)

The team coordinates through one shared Git remote. Each person uses a unique agent ID, a clean queue clone on `main` and a separate research checkout. Forks coordinate only with agents using the same destination. Use Git and Python 3.10 or newer. No queue server or additional package is required.

```mermaid
flowchart TD
    S["Study a mechanical effect and a rival"] --> P["Preview a batch with verified evidence"]
    P --> G["Publish hypotheses and queue entries together"]
    G --> Q["Shared ring on main"]
    Q --> C{"Did the claim push succeed?"}
    C -->|Competing update| Q
    C -->|Yes| W["Work on one hypothesis in a research branch"]
    W --> R["Independent design review and preflight"]
    R --> T["Run and record the approved test"]
    T --> V["Independent result review"]
    V --> M["Merge full history, then complete"]
    W -->|Blocked| B["Release with a reason"]
    B -->|Attempts remain| Q
    B -->|Limit reached| D["Human review"]
```

## Quick start

```sh
git pull --ff-only
python scripts/research.py queue list
python scripts/research.py queue next
python scripts/research.py queue verify
```

These commands inspect availability. To reserve a task with authorized write access, run `python scripts/research.py queue claim --agent your-stable-id`. Start only after an online `LOCK HELD` response. A ring cursor picks the next free entry. The three-item cap applies only in window mode. Renew before expiry, four hours by default.

| Location | What it records |
|---|---|
| [QUEUE.json](QUEUE.json) | Dispatch mode, cursor, work IDs, attempts and decisions |
| [locks/](locks/) | Owner, stage, associated run and lease expiry |
| [audit/](audit/) | Registration, reservation, progress, release and completion events |
| [dead-letter/](dead-letter/) | Items needing human review after the attempt limit |
| [Experiments](../experiments/) | Hypothesis, plan, both reviews, results and report |

For a new question run `python scripts/research.py queue ideas` and follow [the design procedure](../docs/hypothesis-design.md). A title by itself creates a draft. The batch publisher checks the entire set before reserving any Git paths. Keep draft files outside this checkout.

Online changes use an isolated local clone of the published tip and a normal fast-forward push. Startup stops on a dirty checkout, wrong branch or unpublished history. Inspect the remote after any ambiguous failure. Never force-push a lock. Run `--offline` only in a disposable clone for rehearsals. Those commits do not reserve work for the team.
