# CNC turning tool-wear research

This project tests whether a short cut at a common reference speed improves flank-wear estimation at unseen production speeds. See the [proposal](docs/research-proposal.pdf), [LaTeX source](docs/research-proposal.tex) and [pilot worksheet](docs/pilot-protocol.md). The team approves the scientific scope and physical trials.

## Research flow

```mermaid
flowchart TD
    A["Check prior art and feasibility<br/>Log sources and register hypothesis.json"] --> B["Plan a dated attempt<br/>Freeze the comparison, criteria and execution files"]
    B --> C{"Independent design review<br/>design-review.json"}
    C -->|Revise| B
    C -->|Approve| D["Commit the approved design and pass preflight<br/>Wait here if required lab or data access is pending"]
    D --> E["Run the frozen experiment<br/>Commit provisional result.json and REPORT.md"]
    E --> F{"Independent result review<br/>Reproduce or inspect evidence against frozen criteria"}
    F -->|Approve| G["Record the reviewed decision<br/>Advance, drop, retest or mark blocked"]
    F -->|Revise or inconclusive| H["Preserve the provisional result<br/>Record the next test or blocker"]
    G --> I["Commit result-review.json<br/>Update STATE.md, LOG.md and relevant ledgers"]
    H --> I
    I --> K["Next agent resumes from STATE.md and the status queue"]
    I -->|When sharing| J["Push or open a pull request<br/>GitHub Actions checks records, Git order and tooling"]
    J --> K
```

Use the [study gates](docs/study-gates.md) to choose a useful comparison, assess pilot feasibility and scope the main evaluation. The report records what ran, the evidence, deviations and actual resources used. Private inputs stay local. The two independent reviews assess the research, and GitHub Actions checks the repository records. [Full protocol](docs/independent-validation.md) · [Example with both reviews](experiments/spectral-window-length/runs/2026-12-11-01-fixed-hz/)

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

See the [hypothesis workflow](docs/research-workflow.md) for file schemas and handoff rules, and the [GitHub Actions workflow](.github/workflows/research-validation.yml) for the automated checks.
