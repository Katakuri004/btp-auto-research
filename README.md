# CNC turning tool-wear research

> [!TIP]
> **[START HERE — A guide for new teammates and their AI agents](START-HERE.md)**
>
> [Copy the starter prompt](START-HERE.md#start-with-your-agent) · [See how ideas get tested](START-HERE.md#how-an-idea-becomes-evidence) · [Tools and plugins](START-HERE.md#tools-and-plugins) · [File map](START-HERE.md#file-map)

This project tests whether a short cut at a common reference speed improves flank-wear estimation at unseen production speeds. See the [proposal](docs/research-proposal.pdf), [LaTeX source](docs/research-proposal.tex), [pilot worksheet](docs/pilot-protocol.md) and [supervisor decision sheet](docs/measurement-decision.md). The team approves the scientific scope and physical trials.

## What the pilot must show

The two matched cuts share a pre-pair mean flank-wear label. Randomize which speed comes first within adjacent visits. A useful result must survive checks of measurement uncertainty, order, usable coverage and the time and stock required. [Prepare a private assignment sheet](docs/pilot-protocol.md#prepare-the-assignment-and-image-index) after supervisor approval.

| Evidence | What it changes |
|---|---|
| [Diameter and spindle frequency](experiments/diameter-order-budget/runs/2026-12-12-01-feasibility/REPORT.md) | Match the reference diameter across visits. Check whether the feature can stay in the intended frequency range. [Planning calculation](docs/pilot-protocol.md#check-the-geometry-across-visits-before-allocating-stock) |
| [Holding out whole cutting speeds](experiments/time-or-distance/runs/2026-12-12-01-held-speed/REPORT.md) | The time and distance baselines reversed rank. Report both and compare the sensor model with the training median. |
| [Uncertain labels](experiments/paired-label-sensitivity/runs/2026-12-12-01-gain-bounds/REPORT.md) | Show which gains survive credible changes in the reference width. |
| [Order effects](experiments/second-cut-history/runs/2026-12-12-01-order-bias/REPORT.md) | Report the first-position comparison separately. A paired gain cannot establish a lifetime policy. |
| [Deposits on the edge](knowledge/reviews/wear-boundary.md) | Check every station on a [blind reader sheet](docs/pilot-protocol.md#read-a-fixed-zone-under-blind-ids). Keep partial readings and leave their mean blank. |
| [Missing images](experiments/morphology-and-wear-label/runs/2026-12-12-05-missing-mate/REPORT.md) | Link each image to its visit at acquisition. Even a strong match can point to the wrong file. |
| [Public sensor files](experiments/extradrey-exposure-baseline/runs/2026-12-12-02-matched-inventory/REPORT.md) | No MATLAB members matched the 38 selected keys in three archives. The public baseline currently uses workbook fields. |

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
