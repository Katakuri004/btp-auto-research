# CNC turning tool-wear research

**Current bachelor’s proposal** · [DTU report, 56 pages](output/pdf/CNC-TURNING-PROPOSAL-V6.pdf) · [Editable LaTeX and replication files](output/pdf/CNC-TURNING-PROPOSAL-V6-SOURCE.zip) · [Rebuild guide](docs/bachelors-proposal-v6/README.md) · [Evidence and checks](knowledge/reviews/proposal-v6.md)

The proposed turning pilot measures how often a worn corner can be read twice and how much its apparent width changes relative to a clear worn control. Chapter 7 distinguishes public images, a repeat calculation and simulation from the 16-week laboratory plan in Chapter 6. The student copies include names and roll numbers.

[Six-page two-column preprint](output/pdf/CNC-TURNING-PROPOSAL-V5.pdf) · [Preprint source ZIP](output/pdf/CNC-TURNING-PROPOSAL-V5-SOURCE.zip) · [Earlier proposal](output/pdf/CNC-TURNING-PROPOSAL-V4.pdf) · [Earlier evidence review](knowledge/reviews/proposal-v4.md)

### Earlier technical proposal and analysis

> [!IMPORTANT]
> **Version 3** · [19-page LaTeX PDF](output/pdf/CNC-TURNING-PROPOSAL-V3.pdf) · [Editable source ZIP](output/pdf/CNC-TURNING-PROPOSAL-V3-SOURCE.zip) · [Rebuild instructions](docs/bachelors-proposal-v3/README.md) · [Original Chrome edition](docs/bachelors-proposal-v3/CNC-TURNING-PROPOSAL-V3.pdf)
>
> The proposal asks how removing adhered material changes optical flank-wear readings in carbide CNC turning. The [14 computational studies](v3/RESULTS_SUMMARY.md) assess measurement error, uncertainty and feasibility. No physical insert pairs have been measured by the team. See the [reproduction guide](v3/README.md) and [decision memo](v3/review/FINAL_DECISION_MEMO.md).

**[Bachelor’s proposal (V2) · 9-page archive](output/pdf/CNC-TURNING-PROPOSAL.pdf)** · [Editable LaTeX ZIP](output/pdf/CNC-TURNING-PROPOSAL-SOURCE.zip) · [Edit and rebuild](docs/bachelors-proposal/README.md)

The [earlier proposal](docs/bachelors-proposal/README.md) remains available for comparison. Use the Version 3 links above for current work.

[![Shared queue counts and research coverage](docs/progress.svg)](PROGRESS.md)

**[Open PROGRESS.md](PROGRESS.md)** · [Who owns each idea](PROGRESS.md#shared-queue) · [Test results and timing](PROGRESS.md#results-by-hypothesis) · [Daily progress](PROGRESS.md#progress-by-day)

> [!TIP]
> **[START HERE — A guide for new teammates and their AI agents](START-HERE.md)**
>
> [Copy the starter prompt](START-HERE.md#start-with-your-agent) · [See how ideas get tested](START-HERE.md#how-an-idea-becomes-evidence) · [Tools and plugins](START-HERE.md#tools-and-plugins) · [File map](START-HERE.md#file-map)

The related monitoring study asks whether a short cut at a common reference speed improves flank-wear estimation at unseen production speeds. See the [earlier speed-comparison proposal](docs/research-proposal.pdf), [LaTeX source](docs/research-proposal.tex), [pilot worksheet](docs/pilot-protocol.md) and [supervisor decision sheet](docs/measurement-decision.md). The team approves the scientific scope and physical trials.

**Latest team decision.** [S-A3 v2](knowledge/reviews/campaign-2026-12-25/proposal-S-A3-v2.md) is the proposed next check for [M05](experiments/deposit-boundary/hypothesis.json). It asks how much adhered material changes the measured wear on the same insert corner. The check remains on hold pending approval and independent design review.

**What the simulations changed.** In [192 simulated campaigns](experiments/paired-training-transfer/runs/2026-12-22-01-contrast/REPORT.md), pairing training cuts reduced error in the speed–wear coefficient by about 27%. On a new insert the gain over training on the same rows without pairing was **+0.879 µm at 120 m/min and −0.116 µm at 270 m/min**. [See the comparison](experiments/paired-training-transfer/runs/2026-12-22-01-contrast/gain.svg). The speed comparison remains the primary question of that monitoring study. The measurement proposal addresses the reference used to judge both speeds.

**Would a second measurement help?** The [mechanics and ML review](knowledge/reviews/paired-mechanics.md#when-do-two-speeds-beat-a-repeat) explains when switching speeds could beat repeating the more sensitive measurement. See [page 9 of the monitoring proposal](docs/research-proposal.pdf#page=9). A [separate public-data check](experiments/speed-block-order/runs/2026-12-21-01-flow/transfer.svg) uses four constant-speed tools with no paired signals.

**Planning the lathe study?** Use the [campaign worksheet](docs/turning-campaign.md) to estimate time, stock and cost. Two independently checked calculations explain why we plan to **keep every inspection stop and vary which images get measured for training**. See [how pause timing matters in a model](experiments/thermal-history-equivalence/runs/2026-12-19-01-pause/REPORT.md) and [how missing readings can change a decision](experiments/label-thinning-gain/runs/2026-12-19-01-label-mask/REPORT.md). Physical testing awaits approval.

**Do we need another sensor?** In a [simulated comparison](experiments/sensor-common-visits/runs/2026-12-21-01-availability/availability.svg), an identical prediction looked 6 µm better after skipping the last two visits. Use the [same-visit worksheet](docs/turning-campaign.md#how-to-judge-an-extra-sensor) before recommending equipment.

## Work in parallel

**[Design and submit hypotheses](docs/hypothesis-design.md) · [Claim a test](docs/parallel-queue-guide.md) · [See the shared ring](queue/QUEUE.json)**

One agent can develop questions from the evidence while others test different ideas and independent reviewers check their work. Keep a clean checkout for assignments and a separate one for research. Each team member uses a unique ID and the same shared remote. A personal fork has a separate queue.

```sh
python scripts/research.py queue ideas --count 3
python scripts/research.py queue list
python scripts/research.py queue verify
```

These commands only inspect the project. Use the [team guide](queue/README.md) before claiming or publishing.

## What the pilot must show

The two matched cuts share a pre-pair mean flank-wear label. Randomize which speed comes first within adjacent visits. A useful result must survive checks of measurement uncertainty, order, usable coverage and the time and stock required. [Prepare a private assignment sheet](docs/pilot-protocol.md#prepare-the-assignment-and-image-index) after supervisor approval.

| Evidence | What it changes |
|---|---|
| [Wear at matched output](experiments/equal-output-growth/runs/2026-12-13-01-matched-stock/REPORT.md) | Both faster edges showed greater early width. Later increments were mixed. Preserve the early image and the identity of each edge. |
| [Power and wear](experiments/energy-inversion/runs/2026-12-13-01-verification/REPORT.md) | The inverted energy model lost to a simple median on one setting. [Evidence and implications](knowledge/reviews/output-and-energy.md) |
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
    A["Check prior work, a rival mechanism and a falsifier"] --> P["Preview and publish an evidence-backed batch"]
    P --> Q["Claim one item on the shared branch"]
    Q --> B["Plan a dated attempt<br/>Freeze the comparison, criteria and execution files"]
    B --> C{"Independent design review<br/>design-review.json"}
    C -->|Revise| B
    C -->|Approve| D["Commit the approved design and pass preflight<br/>Wait here if required lab or data access is pending"]
    D --> E["Run the frozen experiment<br/>Commit provisional result.json and REPORT.md"]
    E --> F{"Independent result review<br/>Reproduce or inspect evidence against frozen criteria"}
    F -->|Approve| G["Record the reviewed decision<br/>Advance, drop, retest or mark blocked"]
    F -->|Revise or inconclusive| H["Preserve the provisional result<br/>Record the next test or blocker"]
    G --> I["Commit result-review.json<br/>Update STATE.md, LOG.md and relevant ledgers"]
    H --> I
    K["Complete the reviewed item or release its blocker"] --> Q
    I --> J["Merge reviewed history and check the shared ledger"]
    J --> K
```

Use the [study gates](docs/study-gates.md) to choose a useful comparison, assess pilot feasibility and scope the main evaluation. The report records what ran, the evidence, deviations and actual resources used. Private inputs stay local. The two independent reviews assess the research, and GitHub Actions checks the repository records. [Full protocol](docs/independent-validation.md) · [Example with both reviews](experiments/spectral-window-length/runs/2026-12-11-01-fixed-hz/)

## Resume after cloning

Open the folder in an agent and say **“Continue the work left by the previous agent.”** The agent starts with [AGENTS.md](AGENTS.md), [current state](knowledge/STATE.md) and the [session log](knowledge/LOG.md). Use the shared queue to reserve work. The experiment ledger records the evidence and decisions.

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
| [queue/](queue/README.md) | Current assignments, owner leases and recovery records |
| [experiments/](experiments/) | Hypotheses and separate, auditable attempts |
| [knowledge/](knowledge/) | Topic map, source cards, verified claims, reviews, decisions and handoff |
| [refs/](refs/) | Bibliographic library and local legal full texts |
| [data/](data/) | Ignored local inputs and outputs, with a tracked layout guide |
| [books/](books/README.md) | Local textbook access guide and links to the chapter screens |
| [scripts/](scripts/) | Standard-library ledger and usage checks |

Use the [mechanical topic map](knowledge/MECHANICAL-TOPICS.md) and [textbook discovery guide](docs/topic-discovery.md) to develop ideas. The [computational methods screen](knowledge/reviews/computational-methods.md) connects AI and ML options to questions about the turning experiment.

See the [hypothesis workflow](docs/research-workflow.md) for file schemas and handoff rules, and the [GitHub Actions workflow](.github/workflows/research-validation.yml) for the automated checks.
