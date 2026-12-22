# Novelty assessment for the bachelor’s project

**22 December 2026.** [Paired training](../../experiments/paired-training-transfer/runs/2026-12-22-01-contrast/REPORT.md) recovered a simulated interaction more accurately. It failed the useful improvement test on single traces. Retain the order-balanced A versus B study. A more discriminating secondary question is when two speeds beat repeating the stronger signal at the same observation budget. The [derivation and three design choices](paired-mechanics.md#when-do-two-speeds-beat-a-repeat) compare prediction, mount offsets and wear geometry. See [targeted searches](../search-log.md) and C157–180.

The working contribution is to measure the value of changing the speed of a planned observation on the same edge at new production speeds. If a two-observation policy is later examined, compare it with both repeated speeds. Require measured coverage, cost and within-pair change. [Moriwaki](../cards/moriwaki2004cycles.md) already uses extra cycles, [Pusma Jurado](../cards/pusmajurado2026fewshot.md) evaluates first-part references, and [Ståhl](../cards/stahl2014archard.md) uses geometric wear volume. A negative result under credible uncertainty could rule out a costlier intervention for the tested setup. A priority claim remains open.

**21 December 2026.** The [paired training design](paired-mechanics.md) asks whether the identity of two observations on one edge improves a single production-speed estimate at a held speed. The key controls use identical training rows with pairing removed or scrambled. [Nouioua and colleagues](../cards/nouioua2026modal.md) already compare damping and frequency across two turning edges. The squared contrast can reproduce generalized least squares weighting. Test the value of the controlled change in observation speed against matched conventional methods. See C137–156 and the five reviewer questions. A useful effect, a damping interpretation and publication priority each need separate evidence.

**Earlier revision.** The [paired-cut research record](proposal-research.md) supersedes the initial control design below. Kisel et al.'s turning test cut and Koren et al.'s changing-condition force experiments narrow the contribution to the cost and accuracy of two matched, order-balanced observations at the same optical wear checkpoint (C17–C18).

10 December 2026. See the [proposed protocol](../../docs/project-scope.md), [evidence matrix](evidence-matrix.md) and [search log](../search-log.md).

## Closest prior work

| Prior result | Consequence for the contribution |
|---|---|
| Pusma Jurado et al. tested first-part-relative vibration indicators in Swiss-type turning. Relative-feature PLS scored R² of −0.11 on unseen tools in their experiment (C03–C04). | First-pass normalization is an established comparator. Test a separate, fixed-setting measurement cut and quantify its benefit against the same machining checkpoints. [Swiss-type turning study](https://doi.org/10.3390/machines14111378) |
| Colantonio et al. selected six turning tools that saw variable speeds as the outer test set. Wang et al. tested three Vicomtech turning tools with leave-one-tool-out validation (C05–C06). | Both variable-speed testing and whole-tool validation have precedents. Our primary comparison would hold out an entire production speed with independent inserts and use paired continuous VB labels. [Variable-speed turning](https://doi.org/10.3390/s24113432) · [Vicomtech classification study](https://doi.org/10.3390/s26102937) |
| Werthwein describes successive standardizable test cuts on sacrificial stock in a general tool-wear method with a milling embodiment (C08). Lim and Kim tested vibration self-referencing in milling (C07). | The general diagnostic-cut idea and tool-specific references have precedents. The contribution can be a turning validation of the extra pass's measured value and cycle-time cost under a specific production speed shift. [Patent publication](https://patents.google.com/patent/WO2023036828A1/en) · [Milling comparison](https://doi.org/10.3390/machines14090966) |

The exploratory searches for reference cuts, diagnostic cuts, and standard measurement passes located the above prior art. Within the screened records, the proposed combination of a paired single-sensor comparison, cumulative time baseline, whole-speed holdout and measured reference-pass overhead remains a defensible study question. Broader database and cited-by searches are still needed before making a literature-wide priority claim.

## Project options

| Option | Novelty that can be defended | Feasibility and publication condition |
|---|---|---|
| **1. Fixed-condition diagnostic pass** | Estimate the incremental value and cost of controlling the observation setting while the work settings vary. A paired design and direct metrology can distinguish sensing value from elapsed time and expose when an extra pass adds little | Moderate lab effort conditional on CNC, one accelerometer, optical metrology and enough stock and edges. Simple compute. Strongest applied manufacturing case of the three if the pilot passes and errors and overhead support a useful conclusion |
| **2. Public turning-data benchmark** | Quantify the effect of evaluation design and the marginal value of a low-cost sensor using transparent baselines. A split-integrity check by itself is a limited contribution because whole-tool evaluation already exists (C03, C06, C10) | Minimal new machining. Use a documented subset of ExtraDrey's archives and reconcile group IDs with the workbook (C12, C15). Test a different evaluation question from the existing ExtraDrey sensor comparison (C16). Document chronology before running time-based models on Vicomtech (C11) |
| **3. Optical wear measurement** | Characterize whether a low-cost calibrated fixture meets an agreed VB measurement tolerance across observers and remounting, including ambiguous wear boundaries. Prior automated comparison to manual microscope readings already exists (C09) | Moderate effort with a calibrated reference and enough independently worn edges. Substantive results require agreement and repeatability data across the wear range. Inspectable acquisition geometry and failure examples strengthen the case |

For the public benchmark, use tool-disjoint splits for the main results. If testing the effect of mixing tools across splits, match scored observations and training size where practical, then explicitly document which training groups overlap the test tools. Score optical inspections separately from interpolated targets when available. Compare effects within each dataset to respect differences in wear definition and units.

## Six questions for the jury

1. **What is the research contribution?** A test of whether a small, standardized measurement pass yields a better VB estimate across production speeds, and whether the improvement justifies the extra cycle time.
2. **Why might a separate pass help?** It keeps the sensing settings common at each checkpoint. Wear produced at different working speeds can still differ in morphology. Retained images and the per-speed results help interpret where the method works.
3. **Could multiple windows inflate the result?** Use one scored value per inspection, hold out whole speeds and inserts, and fit the model and preprocessing inside training data. Show wear curves and errors per independent insert.
4. **Does the diagnostic pass change the wear it measures?** Check pre- and post-pass microscope readings against repeatability in the pilot. Log the extra time and stock. Switch to a fallback if the pass introduces unacceptable wear or time overhead.
5. **What if the method fails to improve MAE?** Report the effect and uncertainty per insert and speed, along with metrology repeatability and added minutes. This shows when the extra operation is worth doing for this setup. Limited replication supports a feasibility result and a design for a larger study.

6. **Could stuck metal explain the result?** It could change the signal or hide a wear boundary. Turning work already used force and acoustic emission to investigate deposit height (C73–76). Our [boundary review](wear-boundary.md) separates that question from measuring mean width. We propose blind visibility and deposit flags, scoring on complete pre-pair profiles, and repeating the comparison on profiles with no suspected deposit. Show how many visits and tools remain. A shift in gain would limit interpretation without proving why it changed.

## 12 December 2026 · Decision under measurement and order uncertainty

**Proposed contribution.** Quantify how much a common observation speed changes the held-out error for a matched extra turning cut, then test whether that difference is large enough to matter after optical uncertainty, order effects and burden are considered. Report speed-specific effects and the largest assumed change between cuts under which the useful-gain decision survives. A threshold crossing can set an engineering target for the microscope and probe duration. A failure to resolve the margin defines a concrete limit for this setup.

**Prior art narrows the claim.** Diagnostic interventions already exist (C17, C18, C23). Dual magnification helps locate the original edge in earlier turning work (C40). Repositioning uncertainty has been measured with an in-machine confocal system using VBmax (C44–C45). This proposal uses an indexed mean-VB zone, blinded rereads, no-cut reacquisition, and a measured burden comparison. Its open question is the **decision to change the observation speed** under controlled histories. The screen supports a candidate comparison, with literature-wide priority still unknown.

**Challenges for the jury**

1. **Could B simply encounter a different edge?** Bracket selected pairs, predeclare the change cap and show how the [gain bounds](../../experiments/paired-label-sensitivity/runs/2026-12-12-01-gain-bounds/REPORT.md) move with it. A hidden or moving boundary can leave the comparison unresolved.
2. **Does AB/BA balance remove heat or landing effects?** The [order counterexample](../../experiments/second-cut-history/runs/2026-12-12-01-order-bias/REPORT.md) shows a remaining transition term. Randomize within adjacent exposure blocks, record land separately and show the first-position contrast.
3. **How can a low-cost microscope be trusted?** Verify scale and return error against independent geometry, then compare same-image and no-cut dispersion by wear stage. The [CT017 failure](../../experiments/morphology-and-wear-label/runs/2026-12-12-02-flank-alignment/REPORT.md) warns against accepting a good texture match as a wear boundary.
4. **What does an extra cut cost?** Report the incremental cost of switching a planned probe and the complete cost of adding one to passive observation separately.
5. **Can this prove an industrial policy?** The paired study measures an intervention under paired histories. A lifetime comparison needs separately assigned trajectories. If the first-position diagnostic disagrees, report the paired finding with its scope and defer deployment.

The [decision sheet](../../docs/measurement-decision.md) gives the controls. Physical access, station reproducibility, the smallest useful gain and credible change bounds remain open.

## What the common speed actually controls · 12 December 2026

A jury can reasonably ask whether B fixes rotational excitation. The [listed-speed check](../../experiments/reference-speed-rpm/runs/2026-12-12-01-rotation/REPORT.md) shows a mixed span across three edges at the same Vc. [Every listed RPM value](../../experiments/reference-speed-rpm/runs/2026-12-12-02-diameter/REPORT.md) in this workbook can be recovered from nominal geometry. The [interval calculation](../../experiments/diameter-order-budget/runs/2026-12-12-01-feasibility/REPORT.md) translates that observation into a design condition on workpiece preparation.

The proposal can now distinguish **matching the two lands at one visit** from **holding a comparable reference diameter over the wear history**. Compare independently observed RPM and the diameter-defined setting. On the same eligible visits compare a time-and-setting baseline to A and B. Check if the gain survives excluding rotation-linked features in a prespecified sensitivity analysis. If it disappears, report that dependence. This check cannot identify a particular contact mechanism.

The derivation is elementary kinematics. The candidate research contribution is a controlled test of whether the measured benefit of a reference observation survives geometry, sequence and measurement controls at a justifiable burden. The present arithmetic gives no evidence of priority or of an actual decrease in VB error.

## Separate sensor value from an easy baseline

A [hard-turning abstract](../cards/zhou2003monitoring.md) already combines accumulated time and sensor features (C57–C58). In the [small public speed comparison](../../experiments/time-or-distance/runs/2026-12-12-01-held-speed/REPORT.md) travel helped at one withheld speed and hurt at the other. Both lines lost to the training median (C59–C60). This supports a stronger test of added sensor information at each speed. A gain against a weak exposure fit alone could be misleading. The new experiment asks whether controlling observation conditions adds value when all comparators share pre-pair histories and the optical target.

## 14 December · Proposal decisions and queued questions

The [turning evidence review](output-and-energy.md) distinguishes early wear separation from later growth. It also rejects direct inversion of one energy formula at its published verification setting. Equal-output endpoints and electrical monitoring have precedent. Preserve the distinction between the history creating wear and the setting used to observe it. The [four initial desk proposals](../../queue/QUEUE.json) challenge geometry, inspection timing, spatial resolution and duty cycle before adding hardware. Review each against its closest work and record contrary findings before making any novelty claim.
