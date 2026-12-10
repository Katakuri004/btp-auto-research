# Research record and hypotheses

## 10 December 2026 · Proposal revision

**Current recommendation:** Use two matched short cuts at each checkpoint. Use a common reference speed for one cut and the insert's production speed for the other, with balanced order. Run the middle production speed at the reference setting to obtain a same-speed control. See the [current scope](../../docs/project-scope.md) and the [LaTeX proposal](../../docs/research-proposal.tex).

## Evidence that changed the proposal

- **Generic diagnostic cuts have turning precedent.** Moriwaki et al. deliberately varied feed in additional turning cuts to estimate a force-based wear index (C23). Kisel et al. proposed using chip thickness from a test cut to estimate wear intensity (C18). Koren et al. experimentally changed depth of cut and separated its immediate force response from wear effects (C17). The narrow question is the value and cost of standardized observation speed for a matched, optical-VB benchmark.
- **A stronger control was possible with the same equipment.** The earlier comparison bundled different sensing speeds with changes in cut geometry, duration and purpose. Match both short cuts in geometry, engagement and the number of steady revolutions. Balance order and use the same-speed control to quantify repeat effects. Report duration differences and probe wear from the pilot.
- **Advanced software earns its place through a specific question.** Keep CAD for bracket and image-fixture geometry. If pilot frequency features move with fixture or mounting, compare instrumented response at the mount across repeat assemblies. An ANSYS model can support interpretation after it matches measured modes (prior example of a turning hammer test in C21). Adding a simulated wear target would introduce an extra calibration problem. Optional matched no-cut data can help identify rotation-coherent vibration if the pilot reveals that confound.
- **Predictive policy is a later experiment.** A pilot may justify sparse probing, but replaying selective measurements from an always-probed run preserves a different wear history from actual selective use. Estimating the value of a reduced probing policy warrants its own physical comparison.

## Falsifiable hypotheses

| ID | Test and comparison | Failure or unresolved result |
|---|---|---|
| H1 | Leave out all inserts run at each extreme production speed. Equal-weight the insert-level paired MAE difference in mm and compare errors with both the matched production-speed probe and the time-and-settings baseline. Choose a meaningful MAE margin before collecting main data | A small, unstable or reversed gain, or a gain that disappears after controlling for the tested wear range |
| H2 | Bracket paired pilot cuts by calibrated wear images and log added seconds and removed stock. Set tolerances against repeatability and lab goals before main data collection | Probe wear exceeds the tolerance, measurement noise makes that question unresolved, or the workflow exceeds the time or material budget |
| H3, exploratory | On middle-speed inserts compare A/B repeat variation and inspect whether the estimated gain depends on probe order, cutting speed or edge damage | A shift on identical-speed repeat cuts or a strong order effect calls for a protocol change or qualified interpretation |

## Completed result

[Public split audit](public-benchmark.md), independently reproduced from the pinned CSV. Five-nearest-neighbour MAE was **59.72** with mixed-tool training and **104.73** with held-out tools, in native CSV units. The median was best on unseen tools. Same test rows and training counts, 13 tool IDs, ten seeded row selections per tool, and the same three acceleration inputs for ridge and nearest neighbours. This is evidence about evaluation design (C22). The benefit and burden of the proposed probe pair are **UNKNOWN** until lathe measurements.

## Evaluation of other options

| Option | Reason for current ranking |
|---|---|
| Paired reference-speed cut | Preferred because it directly tests whether a small mechanical intervention adds value. Resource fit is conditional on machine time, safe speed changes and optical repeatability. |
| Public turning evaluation | Credible fallback if grouped and chronological fields can be reconciled and the protocol adds to existing sensor comparisons. Opt for small, stratified analyses. The already completed Vicomtech audit does not need the GPU or a large download. |
| Optical agreement | Good fit if optics and worn inserts are available. Compare an inexpensive CAD fixture with a calibrated reference across observers and mounts. Prior image registration and manual microscope comparisons narrow any novelty claim (C09). |
| Modal estimator or full machining simulation | Optional supporting work. Prior research uses structural characterization in turning, and calibrating a new simulator requires measurements. It adds risk to the primary question without a specific pilot finding. |

## Resume here

1. Continue the prior-art search for matched two-pass studies and check exact claim scope. Use [the search log](../search-log.md), plus [the diagnostic prior-art memo](diagnostic-prior-art.md) and [the mechanics memo](mechanics-options.md).
2. Reassess the protocol when the lab inventory is known. Select stable settings, optical repeatability criteria and an overhead ceiling with the supervisor. Run at least one representative pilot trajectory before fixing the checkpoints and significance of a practical error reduction.
3. Update this record with data provenance, protocol changes, measured effect, alternative explanations and executable rerun commands. The next version of the LaTeX proposal should reference these decisions.

## Rebuild the PDF

From the repository's `docs/` directory, run `latexmk -pdf research-proposal.tex`. The proposal cites the shared `refs/library.bib`. The version delivered here was built with MiKTeX using PDFLaTeX and BibTeX and inspected page by page.
