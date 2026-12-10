# Novelty assessment for the bachelor’s project

**Revision after expanded prior-art search:** The [paired-cut research record](proposal-research.md) supersedes the initial control design below. Kisel et al.'s turning test cut and Koren et al.'s changing-condition force experiments narrow the contribution to the cost and accuracy of two matched, order-balanced observations at the same optical wear checkpoint (C17–C18).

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

## Five questions for the jury

1. **What is the research contribution?** A test of whether a small, standardized measurement pass yields a better VB estimate across production speeds, and whether the improvement justifies the extra cycle time.
2. **Why might a separate pass help?** It keeps the sensing settings common at each checkpoint. Wear produced at different working speeds can still differ in morphology. Retained images and the per-speed results help interpret where the method works.
3. **Could multiple windows inflate the result?** Use one scored value per inspection, hold out whole speeds and inserts, and fit the model and preprocessing inside training data. Show wear curves and errors per independent insert.
4. **Does the diagnostic pass change the wear it measures?** Check pre- and post-pass microscope readings against repeatability in the pilot. Log the extra time and stock. Switch to a fallback if the pass introduces unacceptable wear or time overhead.
5. **What if the method fails to improve MAE?** Report the effect and uncertainty per insert and speed, along with metrology repeatability and added minutes. This shows when the extra operation is worth doing for this setup. Limited replication supports a feasibility result and a design for a larger study.
