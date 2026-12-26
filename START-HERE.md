# START HERE · CNC tool wear research

**[Bachelor’s proposal · 31-page PDF](output/pdf/CNC-TURNING-PROPOSAL.pdf)** · [Editable LaTeX ZIP](output/pdf/CNC-TURNING-PROPOSAL-SOURCE.zip) · [Edit and rebuild](docs/bachelors-proposal/README.md)

**How reliable is the wear reading?** The next proposed check compares the same retired corner before and after removing stuck metal. No physical findings are claimed. The review starts on page 2. Pages 25–26 link each calculation to its original report.

**Can a short test cut tell us how worn a lathe tool is?** We want to know whether measuring vibration at one common speed gives a better estimate of wear, and whether the gain justifies the time and metal used.

This is a mechanical engineering bachelor’s project. We keep paper summaries, tests and decisions here so another person and their AI agent can continue without the original chat.

[Read the earlier monitoring proposal (PDF)](docs/research-proposal.pdf) · [See current progress](PROGRESS.md) · [Read the handoff](knowledge/STATE.md) · [Start with your agent](#start-with-your-agent) · [Tools and plugins](#tools-and-plugins) · [File map](#file-map)

> [!IMPORTANT]
> **Where we are on 26 December 2026**
>
> **Several people can now work at once.** [See available work](PROGRESS.md#shared-queue), [learn how to reserve it](docs/parallel-queue-guide.md) or [create better questions](docs/hypothesis-design.md). The original queue PDF describes an older version. Use these links for current commands.
>
> **What did the tests show?** A model trained on [two signals](experiments/paired-training-transfer/runs/2026-12-22-01-contrast/REPORT.md) learned the simulated relationship between speed and wear more accurately. This made little difference when the model got only one signal on a new insert. We still need the lathe experiment to learn whether a common speed helps. See page 9 of the earlier monitoring proposal.
>
> **Latest team decision.** [S-A3 v2](knowledge/reviews/campaign-2026-12-25/proposal-S-A3-v2.md) asks whether material stuck to an insert changes the wear reading on the same corner. This check remains on hold. All 12 existing queue items are complete. See [current status](knowledge/STATE.md).
>
> Three checks shaped the pilot. [Moving a pause](experiments/thermal-history-equivalence/runs/2026-12-19-01-pause/timing.svg) changed a modelled temperature. [Reading different images](experiments/label-thinning-gain/runs/2026-12-19-01-label-mask/inspection.svg) changed whether the speed switch met an example target. [Missing the hardest cuts](experiments/sensor-common-visits/runs/2026-12-21-01-availability/availability.svg) made an identical sensor prediction look better. The [worksheet](docs/turning-campaign.md) explains how to check all three on the lathe once approved.

## Start with your agent

1. **Clone the repository or your fork** with its full Git history. The checks need past commits. If you already have a copy, save your work and bring it up to date.
2. **Open the folder containing [AGENTS.md](AGENTS.md)** in Codex or another agent. Git and Python 3.10 or newer cover the basic checks.
3. **Paste this prompt.**

```text
Continue the work left by the previous agent.
Follow AGENTS.md. Read knowledge/STATE.md and the last three entries
in knowledge/LOG.md. Run python scripts/research.py status.
Read docs/parallel-queue-guide.md. Run queue list and queue verify.
For team work, use the authorized shared remote and a unique agent ID.
Claim one item and wait for LOCK HELD. Work in a separate checkout.
If the team needs new ideas, follow docs/hypothesis-design.md instead.
Preview a batch and publish only with permission. Leave new work free.
Keep local data private. Follow both review steps for any new test.
Finish with the project checks and a handoff for the next person.
```

On Windows, `py -3.12` can replace `python`. If your agent can only read files, ask it to summarize the next step and flag any checks it could not run.

```mermaid
flowchart TD
    A["Read the current state and recent log"] --> B{"Is a task ready?"}
    B -->|Yes| C["Reserve one task before starting"]
    B -->|No| D{"Can we work from published evidence?"}
    D -->|Yes| E["Check sources and propose a testable question"]
    D -->|No| F["Record what is missing and wait for it"]
    C --> G["Write down what to do next"]
    E --> G
    F --> G
```

## The proposed experiment

A lathe spins a workpiece while a tool removes metal. The worn strip on the side of the cutting edge is called **flank wear**. Wear, speed and heat can all change the vibration. To separate those effects, we plan two short cuts with the **same edge** at each checkpoint. We vary which cut comes first.

```mermaid
flowchart TD
    A["Measure the worn edge under a microscope"] --> B["A • Cut at production speed"]
    A --> C["B • Cut at a common speed"]
    B --> D["Use vibration to estimate wear for each cut"]
    C --> D
    D --> E["Compare both estimates with the microscope reading"]
    E --> F["Is the improvement worth the time and metal?"]
```

We plan to test on tools and production speeds the model has never seen. We compare its errors with simpler estimates, including one based on cutting time alone. The [supervisor sheet](docs/measurement-decision.md) explains how we will judge the results.

## How an idea becomes evidence

A **hypothesis** is an idea we can test. A **run** is one attempt to test it. We save each attempt so the next person can see what worked, what failed and why.

**Why keep failed tests?** An image matcher got [23 of 23 complete sets](experiments/morphology-and-wear-label/runs/2026-12-12-04-pairing/REPORT.md) right. When we removed the correct photo, it still chose a wrong one in [4 of 42 challenges](experiments/morphology-and-wear-label/runs/2026-12-12-05-missing-mate/REPORT.md). Now the plan requires a recorded link between each photo and its visit.

```mermaid
flowchart TD
    A["Find an idea in a book, paper or earlier result"] --> B{"Could it improve the study?"}
    B -->|No| C["Write down why we set it aside"]
    B -->|Yes| D["Register the idea and write what would disprove it"]
    D --> E{"Independent design review"}
    E -->|Revise| D
    E -->|Approved| F["Commit the approved plan and run the checks"]
    F --> K{"Required approvals in place?"}
    K -->|No| L["Record what is missing and pause"]
    K -->|Yes| G["Run the test and commit the provisional result"]
    G --> H{"Independent result review"}
    H -->|More evidence needed| I["Keep the original and plan a follow-up"]
    H -->|Checked| J["Commit the review and record the decision"]
```

A different person or agent must review the design before testing. The result reviewer must be independent of whoever proposed or ran the test. The team approves scientific decisions and all physical trials. Ask before deleting files, changing the research question or replacing someone’s manuscript text.

| If the result says… | What we do |
|---|---|
| **Positive** | Keep the idea within the limits of the test. |
| **Negative** | Record why it failed. Set it aside or test a specific revision. |
| **Inconclusive** | Explain what further evidence would settle it. |
| **Invalid** | Preserve the failed attempt and correct the method before trying again. |
| **Blocked** | Record the missing data, equipment or approval. |

## Where the evidence goes

```mermaid
flowchart LR
    A["Log the search"] --> B["List each source"]
    B --> C["Write a paper note"]
    C --> D["Verify the claim"]
    D --> E["Cite it in a draft"]
```

Use legally accessible sources. Mark missing facts **UNKNOWN** and keep turning evidence separate from milling. Only verified claims belong in the manuscript.

For a test, read the dated [REPORT.md](experiments/diameter-order-budget/runs/2026-12-12-01-feasibility/REPORT.md) for the story and [result-review.json](experiments/diameter-order-budget/runs/2026-12-12-01-feasibility/result-review.json) for what a second reviewer checked.

## Passing the work on

```mermaid
flowchart TD
    A["Check the records and set private files aside"] --> B["Write down the next task"]
    B --> C["Update STATE, LOG and DECISIONS"]
    C --> D["Commit the shareable work"]
    D --> E["Share the branch or open a pull request"]
    E --> F["GitHub Actions checks the files and code"]
    F --> G["Next teammate pulls the shared changes"]
```

- **Working together?** Use separate branches and experiment folders. One person combines the changes and updates shared records. To contribute from a fork, send the team a pull request.
- **Keep private files local.** Never upload anything from `data/` to GitHub, an AI chat or another service. Keep textbooks, restricted PDFs, credentials and raw agent logs private.
- **Before handing over**, run `python scripts/research.py check` and record what failed or remains open. GitHub checks the files and code. Independent reviewers assess the science.

## Tools and plugins

**No external plugin is required to get started.** The project includes nine skills, each a short set of written instructions. An agent without built-in skill support can read the same files directly.

| What we use | What it does |
|---|---|
| Codex and the [project skills](.agents/skills/) | Guide each research task when you ask the agent to work. |
| Web search, Crossref and DataCite | Find papers and check publication details. A person or agent still checks the actual passage. |
| Git, the GitHub connector and GitHub Actions | Git shares changes. The connector shows check results. GitHub Actions runs tests on pushes and pull requests. |
| Mermaid | Draws the diagrams in this file on GitHub. If your editor shows code, open the file on GitHub. |
| Python, NumPy, OpenCV and h5py | Python runs the basic checks. Particular data and image studies use the additional libraries. |
| LaTeX and Biber | Rebuild the current article. The earlier speed proposal uses BibTeX. |

**Optional connectors.** Zotero MCP can connect a personal paper library. Paper Search MCP can provide extra search sources. Both need separate setup. A fork does not inherit another person’s accounts or plugins. [Optional configuration](config/codex-config.example.toml) · [Setup instructions](SETUP.md)

## File map

Start with the question you have. Expand a section below for individual files.

| I want to… | Open |
|---|---|
| Understand the project | [README.md](README.md) and the [current proposal PDF](output/pdf/CNC-TURNING-PROPOSAL.pdf) |
| Resume the research | [STATE.md](knowledge/STATE.md), [LOG.md](knowledge/LOG.md) and [AGENTS.md](AGENTS.md) |
| Find out why something changed | [DECISIONS.md](knowledge/DECISIONS.md) |
| Set up another computer | [SETUP.md](SETUP.md) |
| Read a completed test | [Experiment guide](experiments/README.md) and the report index below |
| Check a source | [SOURCES.md](knowledge/SOURCES.md), [paper notes](knowledge/cards/) and [CLAIMS.md](knowledge/CLAIMS.md) |
| Plan a lab meeting | [Project scope](docs/project-scope.md), [pilot worksheet](docs/pilot-protocol.md) and [decision sheet](docs/measurement-decision.md) |

<details>
<summary><strong>Project folders and top-level files</strong></summary>

| Location | What lives here |
|---|---|
| [START-HERE.md](START-HERE.md) | This guide. Share it with a new teammate. |
| [README.md](README.md) | The study overview and workflow diagram. |
| [PROGRESS.md](PROGRESS.md) | Queue, publisher, owner, timing, results, reviewers and daily progress. The queue updates this page and the README graphic together. |
| [AGENTS.md](AGENTS.md) | Instructions the agent follows, including permissions and privacy. |
| [SETUP.md](SETUP.md) | How to check the project and reproduce existing results. |
| [docs/](docs/) | The proposed study and how to run it. |
| [queue/](queue/README.md) | Public task list, current owners, failed attempts and activity records. |
| [experiments/](experiments/) | One folder per idea, with dated tests and findings. |
| [knowledge/](knowledge/) | The shared research record, including papers, decisions and progress. |
| [scripts/](scripts/) | Tools for checking records, planning the pilot and repeating calculations. |
| [refs/](refs/) | The shared [bibliography](refs/library.bib). Keep restricted papers local. |
| [manuscript/](manuscript/) | Drafts for publication. Ask before replacing a human’s writing. |
| [books/](books/) | Local textbooks. The [library guide](books/README.md) explains what a clone includes. |
| [data/](data/) | Private readings, images, assignments and local downloads. See the [data guide](data/README.md). |
| [config/](config/) | Optional connection settings. Keep credentials out of Git. |
| [.agents/](.agents/) → [skills/](.agents/skills/) | Each skill has its own SKILL.md instructions. The citation skill also contains [checking scripts](.agents/skills/verify-claims/scripts/). |
| [.github/](.github/) → [workflows/](.github/workflows/) | The [automated checks](.github/workflows/research-validation.yml) GitHub runs. |
| [.gitignore](.gitignore) | Which local files Git normally skips. Check what you share anyway. |

</details>

<details>
<summary><strong>Study documents in docs/</strong></summary>

| File | Use it to… |
|---|---|
| [Bachelor’s proposal](output/pdf/CNC-TURNING-PROPOSAL.pdf) · [source guide](docs/bachelors-proposal/README.md) | Edit the 31-page report by section. Its [metadata file](docs/bachelors-proposal/metadata.tex) controls the author block. |
| [research-proposal.pdf](docs/research-proposal.pdf) · [LaTeX source](docs/research-proposal.tex) | Read the eleven-page proposal or edit its source. |
| [project-scope.md](docs/project-scope.md) | Understand the current idea and alternatives. |
| [research-brief.md](docs/research-brief.md) | Find the team’s approved question and boundaries once filled in. The team owns this file. |
| [domain-primer.md](docs/domain-primer.md) | Learn the basics of wear. Check original sources before citing. |
| [topic-discovery.md](docs/topic-discovery.md) | Turn a textbook topic into a question worth testing. |
| [hypothesis-design.md](docs/hypothesis-design.md) | Turn a finding into a testable idea and publish a batch. |
| [parallel-queue-guide.md](docs/parallel-queue-guide.md) | Reserve work, renew the time limit, finish or report a blocker. |
| [research-workflow.md](docs/research-workflow.md) | Follow one idea from registration to handoff. |
| [independent-validation.md](docs/independent-validation.md) | See who can review each step and what evidence they need. |
| [pilot-protocol.md](docs/pilot-protocol.md) | Plan a small trial before the main study. |
| [turning-campaign.md](docs/turning-campaign.md) | Budget the lathe work, divide responsibilities and see how the five tests could change the plan. |
| [measurement-decision.md](docs/measurement-decision.md) | Agree with the supervisor on what counts as a useful improvement. |
| [study-gates.md](docs/study-gates.md) | Decide when to proceed, redesign or use a fallback. |
| [venues.md](docs/venues.md) | Compare possible journals and conferences. Recheck dates before submission. |

</details>

<details>
<summary><strong>Research records in knowledge/</strong></summary>

| File or folder | What it tells you |
|---|---|
| [STATE.md](knowledge/STATE.md) | Where the team stopped, next steps and what is missing. |
| [LOG.md](knowledge/LOG.md) | What each session added, in date order. Add new entries at the end. |
| [DECISIONS.md](knowledge/DECISIONS.md) | Why we chose one approach over another. |
| [MECHANICAL-TOPICS.md](knowledge/MECHANICAL-TOPICS.md) | Engineering subjects and ideas to investigate. |
| [search-log.md](knowledge/search-log.md) | What we searched for and where. |
| [SOURCES.md](knowledge/SOURCES.md) | Which papers we included, excluded or still need to check. |
| [cards/](knowledge/cards/) | One note per included source. Each records how much of the source was read. |
| [CLAIMS.md](knowledge/CLAIMS.md) | What a source supports, where to find it and whether it has been checked. |
| [reviews/](knowledge/reviews/) | Comparisons across studies and the scripts for public data checks. |

</details>

<details>
<summary><strong>The nine agent skills</strong></summary>

| Open the instructions | Purpose |
|---|---|
| [lit-search](.agents/skills/lit-search/SKILL.md) | Find papers and keep a record of each search. |
| [paper-card](.agents/skills/paper-card/SKILL.md) | Summarize one source and its limitations. |
| [verify-claims](.agents/skills/verify-claims/SKILL.md) | Check references and match statements to source passages. |
| [synthesize-review](.agents/skills/synthesize-review/SKILL.md) | Compare findings across studies. |
| [gap-to-novelty](.agents/skills/gap-to-novelty/SKILL.md) | Check whether someone has already tested an idea. |
| [experiment-design](.agents/skills/experiment-design/SKILL.md) | Plan a fair turning study and choose measurements. |
| [hypothesis-loop](.agents/skills/hypothesis-loop/SKILL.md) | Register, test and review one prediction. |
| [manuscript-draft](.agents/skills/manuscript-draft/SKILL.md) | Draft a paper section using verified evidence. |
| [session-handoff](.agents/skills/session-handoff/SKILL.md) | Save progress so the next person knows where to begin. |

</details>

<details>
<summary><strong>Experiments and their individual test reports</strong></summary>

Read [experiments/README.md](experiments/README.md) for the layout. Each idea has a `hypothesis.json` describing the prediction. Each test gets a dated folder under `runs/`. Earlier tests stay in place, including ones that failed.

| File in a dated folder | Question it answers |
|---|---|
| `plan.json` | What did we agree to test? |
| `design-review.json` | Did someone independent check the plan first? |
| `result.json` | What happened and what resources did it take? |
| `REPORT.md` | What does it mean in plain language? |
| `result-review.json` | What did the second check confirm or challenge? |

Three early tests predate the two review files. Use the full process for new tests. Extra files in a test folder contain supporting numbers.

| Open the idea | Question | Open a REPORT.md |
|---|---|---|
| [coolant-vibration](experiments/coolant-vibration/) | Does the coolant add vibration? | No report yet |
| [energy-inversion](experiments/energy-inversion/) | Can the energy reading recover wear on one published case? | [Median comparison](experiments/energy-inversion/runs/2026-12-13-01-verification/REPORT.md) |
| [equal-output-growth](experiments/equal-output-growth/) | Did the faster edges add more wear after the first inspection? | [Four histories](experiments/equal-output-growth/runs/2026-12-13-01-matched-stock/REPORT.md) |
| [peak-location](experiments/peak-location/) | Did the widest spot change location? | Waiting for calibrated images |
| [order-mode-crossing](experiments/order-mode-crossing/) | Can a shrinking bar move a resonance into our measurement? | [The decision changed in one of two narrow ranges](experiments/order-mode-crossing/runs/2026-12-14-01-diameter-sweep/REPORT.md) · [Why](experiments/order-mode-crossing/runs/2026-12-14-01-diameter-sweep/basis.md) |
| [wear-alert-blind-interval](experiments/wear-alert-blind-interval/) | Can the smaller average error hide a later warning? | [Paired delay test](experiments/wear-alert-blind-interval/runs/2026-12-14-01-paired-delay/REPORT.md) · [Example](experiments/wear-alert-blind-interval/runs/2026-12-14-01-paired-delay/alerts.svg) |
| [wear-grid-offset](experiments/wear-grid-offset/) | Can ten readings miss a narrow wear band? | [Spacing test](experiments/wear-grid-offset/runs/2026-12-14-01-sampling/REPORT.md) · [Example](experiments/wear-grid-offset/runs/2026-12-14-01-sampling/sampling.svg) |
| [thermal-history-equivalence](experiments/thermal-history-equivalence/) | Can equal cutting time leave different temperatures? | [Model and limits](experiments/thermal-history-equivalence/runs/2026-12-19-01-pause/REPORT.md) · [Timing diagram](experiments/thermal-history-equivalence/runs/2026-12-19-01-pause/timing.svg) |
| [label-thinning-gain](experiments/label-thinning-gain/hypothesis.json) | Can fewer training readings change whether a speed switch is worthwhile? | [Schedule test](experiments/label-thinning-gain/runs/2026-12-19-01-label-mask/REPORT.md) · [Five fits](experiments/label-thinning-gain/runs/2026-12-19-01-label-mask/inspection.svg) |
| [sensor-common-visits](experiments/sensor-common-visits/hypothesis.json) | Do missing visits make a sensor look better? | [Same-visit comparison](experiments/sensor-common-visits/runs/2026-12-21-01-availability/REPORT.md) · [Example](experiments/sensor-common-visits/runs/2026-12-21-01-availability/availability.svg) |
| [speed-block-order](experiments/speed-block-order/hypothesis.json) | Does reversing production speeds change final wear at equal output? | [Wear law and held inserts](experiments/speed-block-order/runs/2026-12-21-01-flow/REPORT.md) · [Error chart](experiments/speed-block-order/runs/2026-12-21-01-flow/transfer.svg) |
| [flank-load-identifiability](experiments/flank-load-identifiability/hypothesis.json) | Can one measured force imply different wear predictions? | [Force ambiguity](experiments/flank-load-identifiability/runs/2026-12-21-01-load/REPORT.md) · [Chart](experiments/flank-load-identifiability/runs/2026-12-21-01-load/partition.svg) |
| [insert-interval-coverage](experiments/insert-interval-coverage/hypothesis.json) | Will a range calibrated on whole inserts work at a new speed? | [Coverage experiment](experiments/insert-interval-coverage/runs/2026-12-22-01-bands/REPORT.md) · [Chart](experiments/insert-interval-coverage/runs/2026-12-22-01-bands/bands.svg) |
| [paired-training-transfer](experiments/paired-training-transfer/hypothesis.json) | Does pairing two training traces improve one estimate on a new tool? | [Training comparison](experiments/paired-training-transfer/runs/2026-12-22-01-contrast/REPORT.md) · [Chart](experiments/paired-training-transfer/runs/2026-12-22-01-contrast/gain.svg) |
| [damping-speed-contrast](experiments/damping-speed-contrast/hypothesis.json) | Can we distinguish changing damping from changing forces? | [Failed check](experiments/damping-speed-contrast/runs/2026-12-22-01-modal/REPORT.md) · [Corrected test](experiments/damping-speed-contrast/runs/2026-12-22-02-modal/REPORT.md) · [Chart](experiments/damping-speed-contrast/runs/2026-12-22-02-modal/bounds.svg) |
| [pause-wear-separation](experiments/pause-wear-separation/hypothesis.json) | Can early and late vibration separate a pause effect from permanent wear? | [Timing controls](experiments/pause-wear-separation/runs/2026-12-22-01-cooling/REPORT.md) · [Chart](experiments/pause-wear-separation/runs/2026-12-22-01-cooling/contrast.svg) |
| [label-structure-flip](experiments/label-structure-flip/) | Can systematic wear-reading errors change the model ranking? | [Inconclusive](experiments/label-structure-flip/runs/2026-12-25-05-structure/REPORT.md) |
| [coupon-layer-compliance](experiments/coupon-layer-compliance/) | Can removing layers from the test piece change its stiffness enough to mask the comparison? | [Static and dynamic checks](experiments/coupon-layer-compliance/runs/2026-12-25-01-layers/REPORT.md) |
| [deposit-boundary](experiments/deposit-boundary/) | Can metal stuck to an edge bias a wear reading that looks clear? | [S-A3 v2](knowledge/reviews/campaign-2026-12-25/proposal-S-A3-v2.md) · On hold |
| [diameter-order-budget](experiments/diameter-order-budget/) | How closely should diameters match? | [Diameter limits](experiments/diameter-order-budget/runs/2026-12-12-01-feasibility/REPORT.md) |
| [extradrey-cross-speed-coverage](experiments/extradrey-cross-speed-coverage/) | Are there enough comparable tools at each speed? | [Speed coverage](experiments/extradrey-cross-speed-coverage/runs/2026-12-11-01-coverage/REPORT.md) |
| [extradrey-exposure-baseline](experiments/extradrey-exposure-baseline/) | What can we learn from time alone, and are the sensor files available? | [Time alone](experiments/extradrey-exposure-baseline/runs/2026-12-11-01-time-only/REPORT.md) · [File catalog](experiments/extradrey-exposure-baseline/runs/2026-12-11-02-archive-alignment/REPORT.md) · [Partial download](experiments/extradrey-exposure-baseline/runs/2026-12-11-03-tar-members/REPORT.md) · [First archive](experiments/extradrey-exposure-baseline/runs/2026-12-12-01-ct017-raw/REPORT.md) · [All three archives](experiments/extradrey-exposure-baseline/runs/2026-12-12-02-matched-inventory/REPORT.md) |
| [matched-land-compliance](experiments/matched-land-compliance/) | Does the workpiece bend differently at the two cutting positions? | No report yet |
| [matched-reference-speed](experiments/matched-reference-speed/) | Does one common test speed improve the estimate? | No report yet |
| [morphology-and-wear-label](experiments/morphology-and-wear-label/) | Can the pictures locate and measure the worn edge? | [Available photos](experiments/morphology-and-wear-label/runs/2026-12-12-01-optical-coverage/REPORT.md) · [Edge outline](experiments/morphology-and-wear-label/runs/2026-12-12-02-flank-alignment/REPORT.md) · [Original edge position](experiments/morphology-and-wear-label/runs/2026-12-12-03-datum-transfer/REPORT.md) · [Matching pairs](experiments/morphology-and-wear-label/runs/2026-12-12-04-pairing/REPORT.md) · [Missing photos](experiments/morphology-and-wear-label/runs/2026-12-12-05-missing-mate/REPORT.md) |
| [paired-label-sensitivity](experiments/paired-label-sensitivity/) | Could an uncertain microscope reading change the decision? | [Uncertain readings](experiments/paired-label-sensitivity/runs/2026-12-12-01-gain-bounds/REPORT.md) |
| [paired-mechanics-residual](experiments/paired-mechanics-residual/) | Do features based on cutting mechanics improve the prediction? | No report yet |
| [reference-probe-burden](experiments/reference-probe-burden/) | When would an extra cut be worth its cost? | No report yet |
| [reference-speed-rpm](experiments/reference-speed-rpm/) | Does one cutting speed keep the rotation rate steady? | [Rotation range](experiments/reference-speed-rpm/runs/2026-12-12-01-rotation/REPORT.md) · [Diameter formula](experiments/reference-speed-rpm/runs/2026-12-12-02-diameter/REPORT.md) |
| [same-speed-thermal-carryover](experiments/same-speed-thermal-carryover/) | Does heat from the previous cut affect a repeat? | No report yet |
| [second-cut-history](experiments/second-cut-history/) | Does taking one reading first change the next one? | [Cut order](experiments/second-cut-history/runs/2026-12-12-01-order-bias/REPORT.md) |
| [sensor-mount-repeatability](experiments/sensor-mount-repeatability/) | Does moving the sensor change what it measures? | No report yet |
| [spectral-window-length](experiments/spectral-window-length/) | Does the recording length change the apparent vibration? | [Recording length](experiments/spectral-window-length/runs/2026-12-11-01-fixed-hz/REPORT.md) |
| [time-or-distance](experiments/time-or-distance/) | Is time or distance a better way to track wear? | [Time vs distance](experiments/time-or-distance/runs/2026-12-12-01-held-speed/REPORT.md) |
| [tool-group-split-audit](experiments/tool-group-split-audit/) | Do models perform differently on tools they have never seen? | [Unseen tools](experiments/tool-group-split-audit/runs/2026-12-10-01-vicomtech/REPORT.md) |
| [warmup-observation-drift](experiments/warmup-observation-drift/) | Do the readings change as the machine warms up? | No report yet |

</details>

<details>
<summary><strong>Topic guides and evidence summaries in knowledge/reviews/</strong></summary>

| Summary | What to look for |
|---|---|
| [book-chapter-mechanics.md](knowledge/reviews/book-chapter-mechanics.md) | Where to find mechanics, materials and design topics in the books. |
| [book-chapter-thermal.md](knowledge/reviews/book-chapter-thermal.md) | Where to find heat, fluid and production topics. |
| [evidence-matrix.md](knowledge/reviews/evidence-matrix.md) | How the first 22 sources shaped the study. |
| [proposal-research.md](knowledge/reviews/proposal-research.md) | How the proposal developed. |
| [novelty.md](knowledge/reviews/novelty.md) | What may be new and which questions a jury could ask. |
| [paired-mechanics.md](knowledge/reviews/paired-mechanics.md) | Why training on two cuts might improve one estimate, and five ways to challenge it. |
| 25 December · Team log and recommendations | [RESEARCH-LOG](knowledge/reviews/campaign-2026-12-25/RESEARCH-LOG.md) · [synthesis](knowledge/reviews/campaign-2026-12-25/synthesis.md) · [threats-current-premise](knowledge/reviews/campaign-2026-12-25/threats-current-premise.md) |
| 25 December · Candidate designs and challenges | [candidates-v1](knowledge/reviews/campaign-2026-12-25/candidates-v1.md) · [candidates-v2](knowledge/reviews/campaign-2026-12-25/candidates-v2.md) · [attack-S-A](knowledge/reviews/campaign-2026-12-25/attack-S-A.md) · [attack-S-A2](knowledge/reviews/campaign-2026-12-25/attack-S-A2.md) · [attack-S-B](knowledge/reviews/campaign-2026-12-25/attack-S-B.md) · [attack-S-C](knowledge/reviews/campaign-2026-12-25/attack-S-C.md) |
| 25 December · Literature notes by subject | [lit-A-evaluation-labels](knowledge/reviews/campaign-2026-12-25/lit-A-evaluation-labels.md) · [lit-B-active-sensing](knowledge/reviews/campaign-2026-12-25/lit-B-active-sensing.md) · [lit-C-physics-models](knowledge/reviews/campaign-2026-12-25/lit-C-physics-models.md) · [lit-D-datasets-sensing](knowledge/reviews/campaign-2026-12-25/lit-D-datasets-sensing.md) · [lit-E-metrology](knowledge/reviews/campaign-2026-12-25/lit-E-metrology.md) |
| 25 December · Measurement proposal and peer review | [proposal-S-A3](knowledge/reviews/campaign-2026-12-25/proposal-S-A3.md) · [peer-review-S-A3](knowledge/reviews/campaign-2026-12-25/peer-review-S-A3.md) · [proposal-S-A3-v2](knowledge/reviews/campaign-2026-12-25/proposal-S-A3-v2.md) |
| [diagnostic-prior-art.md](knowledge/reviews/diagnostic-prior-art.md) | Earlier uses of special cuts to check wear. |
| [mechanics-options.md](knowledge/reviews/mechanics-options.md) | Which mechanical changes might improve the study. |
| [thermal-wear-theory.md](knowledge/reviews/thermal-wear-theory.md) | How heat left by an earlier cut can matter. |
| [turning-dynamics-theory.md](knowledge/reviews/turning-dynamics-theory.md) | How rotation and machine vibration affect the comparison. |
| [lubrication-screen.md](knowledge/reviews/lubrication-screen.md) | How coolant and lubrication could affect readings. |
| [metallurgy-metrology.md](knowledge/reviews/metallurgy-metrology.md) | How material damage and measurement errors can look alike. |
| [output-and-energy.md](knowledge/reviews/output-and-energy.md) | What the public wear and power checks mean for our pilot. |
| [wear-boundary.md](knowledge/reviews/wear-boundary.md) | How we check whether the whole wear boundary can be seen. |
| [computational-methods.md](knowledge/reviews/computational-methods.md) | When a calculation or a machine learning model is useful. |
| [extradrey-coverage.md](knowledge/reviews/extradrey-coverage.md) | Which tools and speeds can be compared in ExtraDrey. |
| [public-benchmark.md](knowledge/reviews/public-benchmark.md) | What changed when we tested on unseen tools. |
| [ref-check.md](knowledge/reviews/ref-check.md) | Which bibliography entries match publication records. |

</details>

<details>
<summary><strong>Individual paper, dataset and patent notes in knowledge/cards/</strong></summary>

Each filename is also the source key used in [SOURCES.md](knowledge/SOURCES.md). Open the note to check whether we read the full text, abstract or release documentation.

| Source note | Topic |
|---|---|
| [ahmed2017edge.md](knowledge/cards/ahmed2017edge.md) | How cutting force varied as metal built up on an edge. |
| [ahmed2019acoustic.md](knowledge/cards/ahmed2019acoustic.md) | Earlier work on estimating deposit height from force and acoustic emissions. |
| [colantonio2024bootstrap.md](knowledge/cards/colantonio2024bootstrap.md) | Uncertainty in turning wear predictions. |
| [daicu2022methodology.md](knowledge/cards/daicu2022methodology.md) | Measuring wear with a microscope. |
| [debarrena2023brnn.md](knowledge/cards/debarrena2023brnn.md) | Remaining tool life and the Vicomtech data. |
| [abeni2025variable.md](knowledge/cards/abeni2025variable.md) | How earlier turning work combined wear curves across speeds. |
| [stephenson1997contour.md](knowledge/cards/stephenson1997contour.md) | How tool temperature changes during a turning cut. |
| [kaye1993spindle.md](knowledge/cards/kaye1993spindle.md) | Why the commanded speed and measured rotation both matter. |
| [alazmi2023fusion.md](knowledge/cards/alazmi2023fusion.md) | How to compare sensors and why the test tools must be separate. |
| [tyler2016coupled.md](knowledge/cards/tyler2016coupled.md) | How speed affects damping and why mounting can affect the estimate. |
| [nouioua2026modal.md](knowledge/cards/nouioua2026modal.md) | How a nearby vibration peak affected wear tracking on two turning edges. |
| [kim2019operational.md](knowledge/cards/kim2019operational.md) | Why a vibration change can signal proximity to chatter. |
| [ee2001decomposition.md](knowledge/cards/ee2001decomposition.md) | Which extra measurements can help divide a force among different parts of a tool. |
| [sikdar2002area.md](knowledge/cards/sikdar2002area.md) | How a worn area and three measured forces changed together. |
| [choudhury2000ratio.md](knowledge/cards/choudhury2000ratio.md) | How two force measurements were used to estimate wear. |
| [he2026decoupling.md](knowledge/cards/he2026decoupling.md) | How earlier work separates wear from operating conditions. |
| [pashmforoush2024turning.md](knowledge/cards/pashmforoush2024turning.md) | How a force model can supply training data for wear estimation. |
| [stemmer2025informed.md](knowledge/cards/stemmer2025informed.md) | What a cutting force equation added when predicting wear at another feed. |
| [umar2026degradation.md](knowledge/cards/umar2026degradation.md) | How a milling study models cumulative damage separately from sensor readings. |
| [albertelli2014modulation.md](knowledge/cards/albertelli2014modulation.md) | How speed modulation can change a temperature trace and damage a coating. |
| [jemielniak1985sequence.md](knowledge/cards/jemielniak1985sequence.md) | Why a speed-order result for a crater cannot establish a flank-width effect. |
| [lapshin2021thermal.md](knowledge/cards/lapshin2021thermal.md) | Where a temperature and vibration model needs independent calibration. |
| [abeni2025cumulative.md](knowledge/cards/abeni2025cumulative.md) | What turning studies already tested when cutting speed changes. |
| [stahl2014archard.md](knowledge/cards/stahl2014archard.md) | Which part of the cutting force can enter a wear model. |
| [angelopoulos2021conformal.md](knowledge/cards/angelopoulos2021conformal.md) | How many independent inserts an uncertainty check needs. |
| [wan2026interval.md](knowledge/cards/wan2026interval.md) | Preprint on estimating wear between inspections, with restricted turning data. |
| [radhakrishnan2017recurrence.md](knowledge/cards/radhakrishnan2017recurrence.md) | Checking wear at fixed intervals in turning. |
| [hoier2018topography.md](knowledge/cards/hoier2018topography.md) | What a thin layer can hide on a worn turning tool. |
| [hoier2019transfer.md](knowledge/cards/hoier2019transfer.md) | Why a surface can still carry material after cleaning. |
| [holst2025segmentation.md](knowledge/cards/holst2025segmentation.md) | A cleaning comparison in milling, measured on the widest point. |
| [insperger2007delay.md](knowledge/cards/insperger2007delay.md) | How one revolution affects the next. |
| [jouini2026mql.md](knowledge/cards/jouini2026mql.md) | Dry turning compared with small amounts of lubricant. |
| [kesriklioglu2018interface.md](knowledge/cards/kesriklioglu2018interface.md) | Temperature where the tool meets a chip. |
| [kisel2025testcut.md](knowledge/cards/kisel2025testcut.md) | Using chips from a test cut to study wear. |
| [abbas2020wiper.md](knowledge/cards/abbas2020wiper.md) | Why two points on a wear curve may represent different inserts. |
| [cuppini1990power.md](knowledge/cards/cuppini1990power.md) | Idle spindle demand changes as a machine warms. |
| [gavahian2023current.md](knowledge/cards/gavahian2023current.md) | Electrical signals and remaining cycles. |
| [han2025power.md](knowledge/cards/han2025power.md) | Spindle power in straight cuts and facing. |
| [jaen2021fusion.md](knowledge/cards/jaen2021fusion.md) | Why repeated windows from one insert need careful evaluation. |
| [zhao2020specific.md](knowledge/cards/zhao2020specific.md) | Testing whether power can recover a wear width. |
| [zhao2023titanium.md](knowledge/cards/zhao2023titanium.md) | Comparing wear after the same amount of titanium was removed. |
| [koren1991flank.md](knowledge/cards/koren1991flank.md) | Estimating wear under changing cutting conditions. |
| [kummel2013turning.md](knowledge/cards/kummel2013turning.md) | Metal sticking to the cutting edge. |
| [kuntoglu2021indirect.md](knowledge/cards/kuntoglu2021indirect.md) | Overview of indirect ways to monitor tools. |
| [lazar2024registration.md](knowledge/cards/lazar2024registration.md) | Aligning images for wear measurement. |
| [li2023vibration.md](knowledge/cards/li2023vibration.md) | Machine vibration, support and changing shaft diameter during turning. |
| [stepan2017chatter.md](knowledge/cards/stepan2017chatter.md) | How removing material changes a flexible workpiece during turning. |
| [lim2026selfreferencing.md](knowledge/cards/lim2026selfreferencing.md) | A comparison method from milling. |
| [liu2024temperature.md](knowledge/cards/liu2024temperature.md) | Temperature in continuous and interrupted turning. |
| [moriwaki2004cycles.md](knowledge/cards/moriwaki2004cycles.md) | Extra turning cycles to measure wear. |
| [namboodri2026processaware.md](knowledge/cards/namboodri2026processaware.md) | Comparing time and settings with sensor models. |
| [parsi2020duplex.md](knowledge/cards/parsi2020duplex.md) | Why a final inspection cannot correct each earlier reading. |
| [pusmajurado2026fewshot.md](knowledge/cards/pusmajurado2026fewshot.md) | Predicting wear with few inspection readings. |
| [salame2024identification.md](knowledge/cards/salame2024identification.md) | Sensors for distinguishing sharp and worn tools. |
| [schibsdat2025greybox.md](knowledge/cards/schibsdat2025greybox.md) | An earlier turning study with multiple camera views. |
| [schibsdat2026extradrey.md](knowledge/cards/schibsdat2026extradrey.md) | The ExtraDrey data, image tests and workbook checks. |
| [schibsdat2026sensorvergleich.md](knowledge/cards/schibsdat2026sensorvergleich.md) | Comparing sensor types in turning. |
| [seidahmed2017volume.md](knowledge/cards/seidahmed2017volume.md) | The difference between a deposit’s volume and a wear width. |
| [seidahmed2020wavelet.md](knowledge/cards/seidahmed2020wavelet.md) | How a study tried to tell deposits apart from wear signals. |
| [siddhpura2013flank.md](knowledge/cards/siddhpura2013flank.md) | Overview of flank wear monitoring in turning. |
| [tabaszewski2022grey.md](knowledge/cards/tabaszewski2022grey.md) | Monitoring wear when turning grey cast iron. |
| [twardowski2019hardened.md](knowledge/cards/twardowski2019hardened.md) | Force and vibration when turning hardened steel. |
| [wang2026csakansformer.md](knowledge/cards/wang2026csakansformer.md) | Combining features to classify wear in turning. |
| [werthwein2023testmachining.md](knowledge/cards/werthwein2023testmachining.md) | Patent on test cuts with a milling example. |
| [xiang2026optical.md](knowledge/cards/xiang2026optical.md) | Optical measurements with a robot. |
| [colosimo2008sampling.md](knowledge/cards/colosimo2008sampling.md) | Choosing where to measure a turned workpiece. |
| [kamratowski2026masks.md](knowledge/cards/kamratowski2026masks.md) | Measuring a wear mask on gear-cutting tools. |
| [zhou2003monitoring.md](knowledge/cards/zhou2003monitoring.md) | Combining cutting time and force readings. |

</details>

[Back to the starter prompt](#start-with-your-agent) · [Current research state](knowledge/STATE.md)
