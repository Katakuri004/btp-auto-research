# Research state

**Updated 12 December 2026. Phase:** Public fallback audit and pilot metrology preparation. The physics-led paired turning proposal is the current comparison. Physical trials await team approval.

## Resume

1. Read `AGENTS.md` and the last three `LOG.md` entries. Run `python scripts/research.py status` (on Windows, `py -3.12` can replace `python`).
2. Continue the [bounded TAR member audit](../experiments/extradrey-exposure-baseline/runs/2026-12-11-03-tar-members/plan.json) after independent design approval and preflight. The [catalogue audit](../experiments/extradrey-exposure-baseline/runs/2026-12-11-02-archive-alignment/REPORT.md) established the three archive candidates at 2.92 GiB total. Inspect a small, separately reviewed raw subset for channels, timestamps and VBmax alignment if TAR access permits.
3. Use the [study gates](../docs/study-gates.md) and [chapter maps](../docs/topic-discovery.md#local-inventory-and-continuation) to distinguish study candidates, supporting controls and fallbacks. Keep the paired pilot, coolant interference, thermal dwell and warm-up checks on hold until the team confirms apparatus and approved operating states.
4. Pin relevant shared execution files and freeze an independent design approval before preflight. Commit the provisional result and artifacts before requesting independent validation. Commit the review to promote its decision and next action. Only the integrator updates shared ledgers.

## Latest deliverables and evidence

- The [README flowchart](../README.md#research-flow) shows the registration, commit and review sequence, including revision paths and where a new agent resumes.
- The [turning decision register](../docs/study-gates.md#turning-decision-register) separates A/B acquisition gain from deployment cost and defines pilot progression and model-conditional speed-holdout evidence. Passive production sensing is a secondary comparator if an eligible signal exists.
- The ledger has 13 candidates and six attempts, including three historical comparisons. Eleven of 19 curriculum lanes have registered hypotheses. M03, M05–M06, M10–M11, M14, M16 and M18 have candidate checks in the [topic map](MECHANICAL-TOPICS.md) that can be registered when selected.
- The reviewed catalogue audit independently reproduced 38 common-band checkpoint keys across three candidate parents. It returned TAR names and left member coverage unresolved. The [optical evidence check](reviews/metallurgy-metrology.md#bench-check-before-machining) specifies how to separate main-flank VB, notch and obscuration on existing inserts.
- The [independent validation protocol](../docs/independent-validation.md) uses frozen Git snapshots, preflight, and separate design and result reviews. The [synthetic acquisition result](../experiments/spectral-window-length/runs/2026-12-11-01-fixed-hz/REPORT.md) found up to 10.725 percentage points of spurious fixed-Hz peak-amplitude contrast in the finite pure-tone grid. Use matched elapsed time to control frequency resolution for this estimator.
- [Chapter discovery](../docs/topic-discovery.md) logs cover, contents or selected body-page checks across ten team-supplied volumes. Arora has discovery-only coverage while copy provenance is pending. One additional thermodynamics PDF was held unopened. The [lubrication screen](reviews/lubrication-screen.md) identifies a guarded coolant interference check as the feasible extension. The [computational screen](reviews/computational-methods.md) keeps CNN/GNN conditional on grouped raw and label coverage.
- [Proposal PDF](../docs/research-proposal.pdf), [LaTeX source](../docs/research-proposal.tex) and [pilot worksheet](../docs/pilot-protocol.md) are preserved at baseline checkpoint `7b62bc1`.
- [Vicomtech](reviews/public-benchmark.md) shows a model-ranking change under tool holdout. [ExtraDrey](reviews/extradrey-coverage.md) has no matched replicated multi-speed cohort under the registered rule. A single-speed exposure baseline is preserved in the [research record](reviews/proposal-research.md).
- Historical and current desktop token counts are unobserved. Run records carry null counts where usage is unavailable. Use named stage accounting when the CLI supplies metrics.

## Open inputs and evidence counts

- Confirm lathe, stock, insert lot, recorded RPM and bandwidth, optical fixture, approved speed envelope and machine time before physical pilot. The actual reference-pass effect remains UNKNOWN.
- Establish acceptable optical and probe-wear uncertainty, the smallest useful VB error gain, minimum usable inserts and visits, and extra time and stock caps with the team. Use pilot observations to judge feasibility. Keep main results out of these choices.
- 59 exploratory source records, 24 included and carded, 27 pending, 8 excluded. 35 verified claims. [DOI verification](reviews/ref-check.md) had 22 registry matches and one online/issue-date difference reconciled against the publisher. The formal systematic round awaits the approved research brief.
