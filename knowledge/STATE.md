# Research state

**Updated 12 December 2026. Phase:** Public optical feasibility and pilot metrology preparation. The physics-led paired turning proposal is the current comparison. Physical trials await team approval.

## Resume

1. Read `AGENTS.md` and the last three `LOG.md` entries. Run `python scripts/research.py status` (on Windows, `py -3.12` can replace `python`).
2. First ready item is the [paired optical candidate](../experiments/morphology-and-wear-label/runs/2026-12-12-01-optical-coverage/REPORT.md). Freeze a calibration and shared-region check on fixed 100×/150× pairs of the same edge. Keep the workbook label timing unresolved until its association is verified. Apply the [bench check](reviews/metallurgy-metrology.md#bench-check-before-machining) to lab images when approved and available.
3. Use the [study gates](../docs/study-gates.md) and [chapter maps](../docs/topic-discovery.md#local-inventory-and-continuation) to distinguish study candidates, supporting controls and fallbacks. Keep the paired pilot, coolant interference, thermal dwell and warm-up checks on hold until the team confirms apparatus and approved operating states.
4. Pin relevant shared execution files and freeze an independent design approval before preflight. Commit the provisional result and artifacts before requesting independent validation. Commit the review to promote its decision and next action. Only the integrator updates shared ledgers.

## Latest deliverables and evidence

- The [README flowchart](../README.md#research-flow) shows the registration, commit and review sequence, including revision paths and where a new agent resumes.
- The [turning decision register](../docs/study-gates.md#turning-decision-register) separates A/B acquisition gain from deployment cost and defines pilot progression and model-conditional speed-holdout evidence. Passive production sensing is a secondary comparator if an eligible signal exists.
- The ledger has 13 candidates and eight attempts, including three historical comparisons. Eleven of 19 curriculum lanes have registered hypotheses. See the [topic map](MECHANICAL-TOPICS.md) for lanes to register later.
- The official CT017 archive matched its release checksum and contains no regular MATLAB member. The predecessor workbook has no selected ES003 keys. An authoritative matching sensor source is needed for the planned three-parent baseline. The [optical audit](../experiments/morphology-and-wear-label/runs/2026-12-12-01-optical-coverage/REPORT.md) verified paired magnifications at eleven distinct end-time keys, with matching heightmaps, no masks and a ten-time overlap with the start convention.
- The [independent validation protocol](../docs/independent-validation.md) uses frozen Git snapshots, preflight, and separate design and result reviews. The [synthetic acquisition result](../experiments/spectral-window-length/runs/2026-12-11-01-fixed-hz/REPORT.md) found up to 10.725 percentage points of spurious fixed-Hz peak-amplitude contrast in the finite pure-tone grid. Use matched elapsed time to control frequency resolution for this estimator.
- [Chapter discovery](../docs/topic-discovery.md) logs cover, contents or selected body-page checks across ten team-supplied volumes. Arora has discovery-only coverage while copy provenance is pending. One additional thermodynamics PDF was held unopened. The [lubrication screen](reviews/lubrication-screen.md) identifies a guarded coolant interference check as the feasible extension. The [computational screen](reviews/computational-methods.md) keeps CNN/GNN conditional on grouped raw and label coverage.
- [Proposal PDF](../docs/research-proposal.pdf), [LaTeX source](../docs/research-proposal.tex) and [pilot worksheet](../docs/pilot-protocol.md) are preserved at baseline checkpoint `7b62bc1`.
- [Vicomtech](reviews/public-benchmark.md) shows a model-ranking change under tool holdout. [ExtraDrey](reviews/extradrey-coverage.md) has no matched replicated multi-speed cohort under the registered rule. A single-speed exposure baseline is preserved in the [research record](reviews/proposal-research.md).
- Historical and current desktop token counts are unobserved. Run records carry null counts where usage is unavailable. Use named stage accounting when the CLI supplies metrics.

## Open inputs and evidence counts

- Confirm lathe, stock, insert lot, recorded RPM and bandwidth, optical fixture, approved speed envelope and machine time before physical pilot. The actual reference-pass effect remains UNKNOWN.
- Establish acceptable optical and probe-wear uncertainty, the smallest useful VB error gain, minimum usable inserts and visits, and extra time and stock caps with the team. Use pilot observations to judge feasibility. Keep main results out of these choices.
- The verified 924 MB CT017 archive stays in the ignored local public-data cache. The remote holds checksums, scripts and reviewed observations. Additional archive downloads depend on the next defined question.
- 60 exploratory source records, 24 included and carded, 27 pending, 9 excluded. 39 verified claims. [DOI verification](reviews/ref-check.md) had 22 registry matches and one online/issue-date difference reconciled against the publisher. The formal systematic round awaits the approved research brief.
