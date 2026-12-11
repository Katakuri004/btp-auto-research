# CNC turning tool-wear research

This project tests whether a short cut at a common reference speed improves flank-wear estimation at unseen production speeds. See the [proposal](docs/research-proposal.pdf), [LaTeX source](docs/research-proposal.tex) and [pilot worksheet](docs/pilot-protocol.md). The team approves the scientific scope and physical trials.

## Resume after cloning

Open the folder in an agent and say **“Continue the work left by the previous agent.”** The agent starts with [AGENTS.md](AGENTS.md), [current state](knowledge/STATE.md) and the [session log](knowledge/LOG.md). The queue is derived from committed records.

```text
python scripts/research.py status
python scripts/research.py coverage
python scripts/research.py check
python scripts/research.py tokens
```

Use Python 3.10+ for the core workflow. On Windows, `py -3.12` can replace `python`. See [setup and optional tools](SETUP.md).

| Path | Contents |
|---|---|
| [docs/](docs/) | Team-owned brief, proposal, workflow and physical pilot protocol |
| [experiments/](experiments/) | Hypothesis queue and separate, auditable attempts |
| [knowledge/](knowledge/) | Topic map, source cards, verified claims, reviews, decisions and handoff |
| [refs/](refs/) | Bibliographic library and local legal full texts |
| [data/](data/) | Ignored local inputs and outputs, with a tracked layout guide |
| [scripts/](scripts/) | Standard-library ledger and usage checks |

Use the [mechanical topic map](knowledge/MECHANICAL-TOPICS.md) and [hypothesis workflow](docs/research-workflow.md). A finished attempt should let someone else understand the decision and rerun the public or synthetic portion from a clean clone.
