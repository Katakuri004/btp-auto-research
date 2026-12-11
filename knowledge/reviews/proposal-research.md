# Research record and hypotheses

## 11 December 2026 · Physics-led pilot refinement

The [pilot worksheet](../../docs/pilot-protocol.md) links four parts of the causal chain. Production settings accumulate wear and residual heat. Observation settings alter chip load dynamics and thermal input. The accelerometer reads those forces through the holder, stock and support. Optical mean VB summarizes only the defined flank wear geometry. Directly matching observations controls the geometry, while phase timing and optical/structural checks bound the interpretation.

- **H3a, time and heat.** At comparable optical wear, a common-speed repeat should be stable across the planned wait and across early and late steady segments to within the local repeat band. Repeat at two safe delays if practical. An order or delay effect calls for changing the schedule or reporting a sequence-specific result. Thermal papers C24 and C28 motivate this check.
- **H3b, dynamics.** Report both equal-revolution and common-duration sensitivity results. The common-duration run changes feature-extraction time only; it uses the same raw paired trials and labels. Loss of an apparent effect, large no-cut components or speed-dependent invalidity weaken the wear interpretation. C21 and C25 motivate keeping setup and stability comparable.
- **H3c, wear geometry.** Retain mean VB as the model target. Preserve the width profile and local maximum, and score a blinded subset at both the image reading and full reimage levels. Flag concealed regions and local damage. See C09 and C26–C27. Keep post-visit image measurements outside predictors.

The worksheet verifies an illustrative pair at equal diameter, feed, depth and steady revolutions. Both remove roughly 311 mm³, while the respective windows last 3.142 s and 2.094 s. A closed-form heat-balance example shows a duration effect at equal mechanical work under its stated assumptions. Neither calculation uses measured wear or predicts tool temperature for our lathe. Decisions, failure criteria and proposed data fields are ready for supervisor review.

### What the public fallback can test

The [ExtraDrey coverage audit](extradrey-coverage.md) found zero exact two-speed or three-speed combinations with at least three labelled parent tool IDs per speed after removing reused parent IDs. The best replicated nominal cell was C45 at 230 m/min, f = 0.25 mm/rev and ap = 1.6 mm. A single-setup/batch subset of that cell has 49 numeric labels from three parent tool IDs. Physical insert/edge mapping and raw alignment remain UNKNOWN. See C29.

I ran an exposure-only check on the pinned public workbook, grouping by the workbook's parent tool ID. The fixed affine fit uses end-of-cut elapsed time, equal total fitting weight per parent tool, a nonnegative slope and nonnegative predictions. The comparator is a training weighted median. Each fold holds out the whole parent ID. Scores are averaged equally over test tool IDs. The label is the workbook's maximum flank wear, VBmax, converted from µm to mm. See C30.

| Exploratory cohort at 230 m/min | Parent tool IDs | Label rows | Median MAE (mm) | Time-only MAE (mm) |
|---|---:|---:|---:|---:|
| Nominal cell, pooled setups and batches | 9 | 147 | 0.04214 | 0.02492 |
| SE005 setup and C2839 batch | 3 | 49 | 0.03482 | 0.02615 |

The time-only fit had lower error than the median on seven of nine nominal-cell tool IDs and two of the three tighter controls. This establishes a useful descriptive baseline for those labels. The small, selected subsets and the dataset's different wear measure limit the scope. The audit did not train vibration models or verify raw measurement timing. The probe-pair effect and overhead still require the lathe pilot.

```powershell
py -3.12 knowledge/reviews/extradrey_coverage.py
py -3.12 knowledge/reviews/extradrey_time_baseline.py
```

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
