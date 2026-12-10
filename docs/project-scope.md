# Bachelor’s project proposal

**Status:** Proposed on 10 December 2026. The supervisor and team own scope approval and lab sign-off. Record the approved research question in [the research brief](research-brief.md).

## Recommended study

**Working title:** Fixed-condition vibration measurements for flank-wear estimation in CNC turning across cutting speeds

**Research question:** When a model encounters a production cutting speed absent from its training data, can a short diagnostic pass at fixed settings reduce flank-wear estimation error enough to justify the extra machining time?

Test external longitudinal CNC turning on one lathe, one metal stock grade and lot, one insert grade and geometry, and one coolant regime. Vary production cutting speed, holding feed per revolution and depth of cut constant. Use one fixed accelerometer mounting and optically measure the mean flank-wear land width, VB, in mm. Predict wear at the current checkpoint.

At each wear checkpoint, record vibration from a normal cutting pass, then from a short pass at a common diagnostic setting. Compare models on the same held-out edges and optical labels. A fixed diagnostic setting controls the speed and cutting geometry at the time of sensing. Differences accumulated during production, including wear shape, still carry across to the diagnostic measurement.

**Defensible contribution:** A paired turning experiment that measures how much the diagnostic pass improves estimation on edges run at an unseen production speed, relative to ordinary cutting vibration and cumulative cutting time. Report the gain alongside measurement repeatability, time and stock consumed by the pass. The test gives an engineering result even if the additional pass proves unhelpful.

First-part vibration normalization and leave-one-tool-out validation have already been tested in turning (C03, C04, C06). A patent describes repeated test machining on sacrificial stock, with milling as an example (C08). The proposed contribution is the controlled, quantitative comparison in turning. The closest prior work and limits of the search are in [the novelty assessment](../knowledge/reviews/novelty.md).

## Pilot and experiment

| Decision | Proposed choice |
|---|---|
| Equipment | One CNC turning centre, three approved working speeds, matching stock and inserts, one fixed-mounted accelerometer and logger, and a calibrated microscope or camera |
| Experimental unit | One fresh edge on each of nine independent inserts, three per speed. Use one or two additional pilot edges to estimate timing and settle the protocol |
| Run schedule | Balance the speed order across lab sessions and record stock lot, insert ID, day, actual Vc (m/min), f (mm/rev), ap (mm), coolant, and total time in cut |
| Checkpoints | Aim for 6–10 usable measured checkpoints per edge if the pilot confirms wear progression and enough machine time. Assign the same checkpoint ID to the two signals and the wear image |
| Reference pass | Fix the diagnostic Vc, f, ap, stock geometry and measurement window across runs. Log actual speed, vibration and time including transitions. Collect both signals with the same sensor, mount, settings and usable window duration |
| Wear measurement | Calibrate the optical scale at the actual magnification, define the VB measurement zone and edge reference, retain images, and repeat a subset using a second observer or blinded repeat reading. Record chipping, notch wear and built-up edge separately |
| Pilot gate | Confirm repeatable optical VB, stable vibration, a useful overlapping VB range across speeds, and enough machine time and stock for independent trajectories. Check pre/post diagnostic-pass VB change against optical repeatability at representative checkpoints and account for measurement setup repeatability |

The lab supervisor selects the machine, material, cutting settings, and stop criteria. Obtain a legal copy of ISO 3685 for any claimed standard procedure. The public [ISO catalogue entry](https://www.iso.org/standard/9151.html) describes its scope.

Use the pilot's measured time per complete edge trajectory to estimate machine hours and material. Include cutting, speed changes, optical checkpoints and workpiece preparation. Book the full planned run time before freezing the design.

If the pilot supports only two speeds, three independent edges per speed can support a smaller feasibility study. Use held-out edges within the observed speeds for the main comparison. Report the two one-speed-to-the-other transfers as exploratory. If the facility cannot support independent trajectories with reliable labels, use the public-data option.

## Evaluation to freeze after the pilot

- **Target and sample:** One VB value per checkpoint. Use only features available up to that checkpoint. Aggregate a small, identical feature set from steady signal windows per pass so the wear label is scored once. Keep pilot edges outside the confirmatory analysis.
- **Comparisons:** Fit a simple cumulative production cutting time baseline. For three speeds, also test time plus production Vc. Fit the same ridge regression to that baseline's inputs and either normal-pass or diagnostic-pass vibration features. Compare each against the baseline and against each other. Fix the feature set, penalty and decision margin from the pilot and engineering needs, or tune only within training groups.
- **Primary split:** In each of three folds hold out a whole production speed and every insert run at that speed. Fit all preprocessing and models using the other two speeds. Report the middle-speed fold and the two extreme-speed folds individually. Evaluate only comparable rows for all models and report missing and unpairable checkpoints.
- **Secondary split:** Hold out one complete insert with its speed represented among training inserts. Use this result to show how much performance changes when the production speed is familiar. Keep all readings, windows and images from an insert together.
- **Primary outcome:** Difference in mean per-insert MAE in mm between the two vibration models, with insert-level results shown. A practically useful effect beats both the time baseline and the ordinary vibration model by a pre-specified margin justified by metrology repeatability and the added cycle time. Show signed errors, late-wear results when supported, and the range of VB actually tested.
- **Interpretation:** Nine trajectories support a small, clearly bounded engineering study. Discuss variability across inserts, material and machine limits, and operator or fixture effects. Publish the protocol and evaluation code if approved. Keep measured project data local.

## Alternatives if resources dictate

| Alternative | Testable contribution | When to choose it |
|---|---|---|
| Public-data benchmark | Compare grouped versus randomly mixed evaluation, then test the value of accelerometry over a time baseline on unseen tools and cutting conditions with verified labels. Use a second dataset to check whether the grouped-split effect recurs | Limited machine time or unavailable calibrated labels. Start with a documented subset of [TU Hamburg ExtraDrey](https://doi.org/10.15480/882.17237) and use the [Vicomtech release](https://github.com/Vicomtech/dataset-machine-tool-wear) for tool-wise evaluation |
| Low-cost optical metrology | Compare a calibrated camera and simple fixed lighting jig to the lab reference microscope on the same edges. Quantify repeatability and agreement by wear level, operator and imaging setup. Compare the jig with free repositioning and log unreadable or ambiguous edges | Reference microscope and worn inserts available, with limited access to machining or vibration logging |

The ExtraDrey companion already compared sensor types (C16). The publication case for the benchmark depends on a fresh question about unseen-tool or unseen-condition performance, simple baselines and independent replication. ExtraDrey documents cutting time and labels per observation (C15). The optical study needs pre-specified agreement limits and a reproducible measurement uncertainty analysis. Prior machine-vision work has already compared automated turning wear measurements with microscope readings (C09).

## Decisions for the lab meeting

1. Confirm the lathe model, available stock and insert, sensor and logger, reference microscope, number of independent inserts, and bookable machine hours.
2. Approve the experimental direction or one fallback. Use the pilot to set the speed levels, checkpoint schedule, measurement tolerance, maximum lab time and stock, and minimum useful MAE improvement.
3. Use the project demonstration, data dictionary, paired wear plots, and group-held-out analysis as the bachelor’s deliverables. Choose a manufacturing venue after the pilot and according to the department’s submission or acceptance requirement. See [the venue shortlist](venues.md).
