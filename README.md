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
| [books/](books/README.md) | Local textbook access guide and links to the chapter screens |
| [scripts/](scripts/) | Standard-library ledger and usage checks |

Use the [mechanical topic map](knowledge/MECHANICAL-TOPICS.md) and [textbook discovery guide](docs/topic-discovery.md) to develop ideas. The [computational methods screen](knowledge/reviews/computational-methods.md) connects AI and ML options to questions about the turning experiment.

For each new attempt, follow the [hypothesis workflow](docs/research-workflow.md) and [independent validation protocol](docs/independent-validation.md). Commit the approved design, run preflight, commit the provisional result, then record an independent review before advancing or dropping a hypothesis. [GitHub Actions](.github/workflows/research-validation.yml) checks records and runs the tooling tests on pushes and pull requests. Public and synthetic checks should be reproducible from a clone.
