# CNC turning campaign worksheet

**Supervisor draft · 21 December 2026** · [Proposal, pp. 6–9](research-proposal.pdf) · [Pilot](pilot-protocol.md) · [Approval sheet](measurement-decision.md) · [Live queue](../PROGRESS.md#shared-queue)

**Decision to make.** When a short observation cut is already planned, does switching from production speed A to reference speed B reduce error in pre-pair mean flank width enough to justify its cost? Keep the same insert seated, match the two lands, balance AB and BA and measure both against one optical reading. The team must approve the apparatus, useful gain and budget before the main experiment.

## What fits in the core study?

| Planned visits per main insert | Inserts across three production speeds | Pre-pair profiles | Matched diagnostic cuts | Test profiles per extreme speed at full coverage |
|---:|---:|---:|---:|---:|
| 6 | 9 | 54 | 108 | 18 on three inserts |
| 8 | 9 | 72 | 144 | 24 on three inserts |
| 10 | 9 | 90 | 180 | 30 on three inserts |

These are planning cases. Reserve one fresh edge on each of nine independent inserts. Keep one or two pilot edges separate. Production passes, invalid attempts, extra bracket images, no-cut repeats and any spares come in addition. The middle speed gives same-speed controls. Hold out all three low-speed inserts together, then all three high-speed inserts together. Repeated visits never increase the independent insert count.

**Run the inspection comparison first.** For an insert with eight measured visits, keep visits 1, 2, 4, 6 and 8 or visits 1, 3, 5, 7 and 8. Each schedule uses five of eight readings. Within a six-insert training fold that would use 30 of 48 labels and withhold 18 (37.5%). The 24 test labels stay measured and unchanged. This illustrates a potential reduction in reading effort. Collect all planned images in this study.

## Fewer readings and fewer stops are separate decisions

1. **Keep the machine sequence unchanged.** Capture all scheduled images and retain the complete pre-pair width profile. For each training fold, compare the two five-reading schedules above. Time the offline annotation work. Compare fits using only the retained measurements with fits using interpolated training widths. Full test widths stay measured.
2. **Check late wear explicitly.** In [q-0005](../experiments/label-thinning-gain/runs/2026-12-19-01-label-mask/REPORT.md), filling visits 3, 5 and 7 changed the guarded 5 µm example decision in four of 360 curved cases. Filling 2, 4 and 6 did so in none. The four were concentrated at one held speed and one signal response. The schedules differ at several visits. These calculations cannot identify a unique best inspection time.
3. **Count machine savings only after a separate trial.** Omitting an image during analysis leaves the original pause intact. Omitting the physical stop changes recent exposure. [q-0004](../experiments/thermal-history-equivalence/runs/2026-12-19-01-pause/REPORT.md) gives a modelled counterexample to matching on cumulative time and final wait alone. If the team later wants to remove stops, first compare an image visit with an equal-duration pause without imaging and with uninterrupted production on separate, approved histories. Match output and use common terminal inspections. Defer until independent inserts and a time budget are available.

[The two schedules and their predictions](../experiments/label-thinning-gain/runs/2026-12-19-01-label-mask/inspection.svg) · [Matched histories](../experiments/thermal-history-equivalence/runs/2026-12-19-01-pause/timing.svg)

## Which ideas from the alternative transfer?

The team-supplied *Tool life and tool wear in CNC machining* proposed an end-milling campaign. Its gap IDs below trace the design ideas only. All tests here concern longitudinal turning or a statistical method. The [evidence log](../knowledge/search-log.md#19-december-2026--turning-proposal-extensions) records the sources, limits and selection decisions. No proposed effect size or purchase price carries over.

| Source idea | Turning version and cheapest check | What would change the plan? |
|---|---|---|
| GAP-03 · Sparse labels | [q-0005](../experiments/label-thinning-gain/hypothesis.json) compares all training measurements, retained measurements alone and offline interpolation within each training insert. The [synthetic screen](../experiments/label-thinning-gain/runs/2026-12-19-01-label-mask/REPORT.md) supports retaining both masks for a real-data audit. | At each speed, report changes in paired gain and absolute errors. Preserve full inspection if either offset changes the decision or exceeds the approved tolerance. |
| GAP-09 · Sensor value | [q-0006](../experiments/sensor-common-visits/runs/2026-12-21-01-availability/REPORT.md) showed how unequal visit coverage can bias a simulated sensor comparison. If equipment is available, compare vibration, vibration plus spindle current, and dynamometer force on synchronized cuts. | Retain a channel only with adequate coverage and useful error improvement for the added time and cost. Missing optional signals never exclude a pair from the primary analysis. |
| GAP-18 · Production history | The [q-0007 test](../experiments/speed-block-order/runs/2026-12-21-01-flow/REPORT.md) found an order effect in some models. All supported ranges based on public constant-speed histories included both signs. [Abeni's schedules](../knowledge/cards/abeni2025variable.md) differ in exposure. | Keep one production speed per insert. Check the [Wear article](../knowledge/cards/abeni2025cumulative.md) for overlap. Defer reversed histories until the predicted contrast exceeds measurement uncertainty with a consistent sign. |
| H3 · Paired training | [Learn from matched A and B observations](../knowledge/reviews/paired-mechanics.md) using the primary visits. Retain optical labels for training and blind scoring. Compare using A alone on each held insert. | Account for both training observations, optical readings, pilot calibration and computing. Record any added stationary checks separately. A single input at prediction time does not establish saved passes on a real trajectory. |
| GAP-14 · Force-driven wear | [q-0008](../experiments/flank-load-identifiability/hypothesis.json) changes the chip and flank contributions at the same net force. Hold geometry, sliding distance and hardness fixed and test the known-load limit. | If multiple widths fit one trace, treat force as an empirical predictor. Physical inference requires a defensible contact load and independently checked wear geometry. |
| GAP-06 · Uncertainty | [q-0009](../experiments/insert-interval-coverage/hypothesis.json) simulates separate calibration and test inserts, one worst-visit score per calibration insert, and a shift to a new speed. | Report width, unbounded cases and coverage of complete histories separately. The [ordinary 90% split rank](../knowledge/cards/angelopoulos2021conformal.md) needs at least nine calibration inserts in addition to fitting and testing. Keep individual errors and optical bounds in the present study. |

The existing [thermal test](../experiments/thermal-history-equivalence/hypothesis.json) changes an internal pause. Reversing production blocks and balancing AB/BA investigate different questions. Every desk test requires [separate design and result reviews](independent-validation.md). A simulated example can identify a failure mode. Only measured turning evidence can establish its size here.

### Controls and data products

- **GAP-01 · Validation.** Retain the [whole-tool split audit](../knowledge/reviews/public-benchmark.md) and the primary unseen-speed comparison. To estimate the cost of also withholding speed, optionally score the same unseen insert twice. Compare training on the six other-speed inserts with training on two different inserts per speed, including its two same-speed peers. Rotate the eligible training subsets, average within the scored insert first and report the changed training mix. Keep this descriptive check outside model selection.
- **GAP-02 · Reusable records.** Use the [existing local schema](pilot-protocol.md#local-record-structure). Keep the original signals, images, calibrations and exclusions local. One insert, edge, visit, phase and pass key must identify each observation. Retain raw and derived values separately. Share a blank schema, versioned analysis and reviewed summaries. No external data release is proposed.
- **GAP-15 · Tool life.** Preserve time and distance baselines. Fitting speed, feed and depth exponents to life would require independent variation in those factors and a fixed criterion with observed or censored lives. Feed and depth are fixed here. Keep that question outside the core study.

### Rules for the two comparisons using the same cuts

1. Assign independent inserts to folds **before** scaling, tuning, masking or interpolating. Within an inner split use only its fitting inserts. Fix tuning rules and insert weights. Never reconstruct a missing optical reading for evaluation. Interpolate only purposefully hidden, valid training points between two retained anchors on the same insert. Use elapsed cutting time. Do not bridge an invalid observation or extrapolate.
2. For each arm, refit A, B and the exposure and median baselines under those same rules. Save one prediction per eligible visit and method. For each insert calculate MAE(A) − MAE(B) in mm. Report the change from the dense-label gain, each MAE, the range across masks and the decision at each speed. Compare retained-only with reconstructed training to isolate the effect of interpolation. Label savings do not imply that skipping a physical interruption would leave wear unchanged.
3. Check time alignment, units, idle trace, bandwidth, clipping and calibration of optional channels before comparison. Record the cost of the instrument and any mounting change. Compare each channel set using matching training and evaluation visits, feature rules and exposure inputs. Report common-set counts and exclusions by speed, order and wear stage. An empty stratum is unscorable. A dynamometer measures force. The wear reference is the pre-pair image.
4. Compare each optional arm with the full eligible vibration analysis. Report how much of a change comes from restricting the sample. An equal forecast on identical rows must score equally. Predeclare the useful gain, acceptable absolute-error increase, coverage floor and cost ceiling before inspecting test errors.

### How to judge an extra sensor

Suppose a current trace is missing near the end of an insert's life. The vibration model must still predict those difficult visits. A current-assisted model that skips them faces an easier test if errors rise with wear.

![Example of a misleading sensor comparison](../experiments/sensor-common-visits/runs/2026-12-21-01-availability/availability.svg)

[In the synthetic test](../experiments/sensor-common-visits/runs/2026-12-21-01-availability/REPORT.md), keeping 18 of 24 visits preserved every early reading but lost all six late ones. A copy of the vibration model and a model that helped only at high wear gave identical predictions on the retained visits. The actual value of such a sensor at high wear would be **unknown** from those observations.

**Freeze three comparisons before scoring.** For each held speed, form the set of eligible vibration pairs with a usable pre-pair width. Mark the subset where the extra signal passes the timing and quality checks for both A and B. Use that same subset for all four predictions when asking if the sensor changes the advantage of B. Within each fold, distinguish the production vibration fit trained on all eligible training visits from the vibration fit trained on exactly the optional model's training rows.

| Question | Prediction and scoring rule |
|---|---|
| Does the signal add information? | Compare the two models fitted on identical training rows. Score both on identical held-out pairs with the extra signal. |
| Did losing visits change the difficulty? | Score the frozen production vibration fit on all eligible pairs and again on that same subset. Report the difference. On the subset, also compare the two vibration fits to isolate the effect of reduced training data. |
| Is the sensor worth its cost in use? | For each probe, take the optional prediction when the signal passes a rule available at decision time. Otherwise use the production vibration prediction. Compare this policy with vibration over **all** eligible visits. If failure is only detectable afterwards, mark the policy infeasible. |

**Fill once per insert, speed, probe and channel.** Summarize A and B on the joint subset separately from the single-probe fallback. Set the late-stage definition from the pilot before scoring. A missing or unusable optical target is a separate loss common to every method.

| Planned | Valid VB and vibration pairs | Both optional probes valid | Late retained / eligible | Failure reason and detection time | Matched gain (mm) | All-visit fallback gain (mm) | Extra min and INR |
|---:|---:|---:|---:|---|---:|---:|---:|
| | | | | | | | |

Calculate errors within insert and weight inserts equally at each speed. If a whole insert disappears, leave the planned matched speed estimate blank and report the lost insert. A stage with no observations has no error estimate. Preserve the primary vibration result and defer any claim for a stage without the agreed coverage. The [review of earlier sensor work](../knowledge/cards/alazmi2023fusion.md) also explains why feature selection must stay inside the training inserts.

## Time, stock and cost worksheet

Use pilot measurements and dated lab quotes. Record low and high estimates separately for each feasible visit count. An unknown price stays **UNKNOWN** until confirmed. Enter zero only for documented no-charge items. Do not count bundled costs twice.

| Input | Unit and basis | Low | High |
|---|---|---:|---:|
| Setup and calibration occupying the lathe | h across sessions | UNKNOWN | UNKNOWN |
| Pilot, including pilot repeats | h, excluding setup above | UNKNOWN | UNKNOWN |
| Main production | h of production outside diagnostic visits | UNKNOWN | UNKNOWN |
| Occupied visit time by speed and order | s from stop to return, both probes and on-machine imaging | UNKNOWN | UNKNOWN |
| Main repeats and lost visits | additional h outside successful visits | UNKNOWN | UNKNOWN |
| Offline optical work | person-hours for reading and checks | UNKNOWN | UNKNOWN |
| Machine and operator | INR/h, specify bundled services | UNKNOWN | UNKNOWN |
| Stock by grade and lot | blanks × INR/blank, include preparation and unusable lengths | UNKNOWN | UNKNOWN |
| Inserts | units required × INR/unit, including pilot and spares | UNKNOWN | UNKNOWN |
| Fixture, instruments and consumables | INR, separate core and optional items | UNKNOWN | UNKNOWN |
| Bookable machine hours and total approved spend | h and INR | UNKNOWN | UNKNOWN |

**Hours.** Add setup, pilot, main production and extra repeat hours to the sum of occupied main-visit seconds divided by 3,600. Estimate the latter separately by speed and AB/BA order using the planned visit counts. Count offline work as labour only. Compare each scenario with available hours.

**Stock.** Draw the production and diagnostic lands for each bar. Include approach, chuck and support clearances, preparation, kerf and unusable ends. Check [diameter across visits](pilot-protocol.md#check-the-geometry-across-visits-before-allocating-stock). If each verified layout supplies P usable paired visits, allocate at least the ceiling of planned visits divided by P for each compatible group of blanks. Account for pilots, repeats and any production-only stock separately. A geometrically unusable layout cannot be rescued by quoting removed volume alone.

**Spend.** Multiply billable hours by the quoted rate and add uncovered stock, inserts, fixtures, instrumentation, labour and consumables. Show the total for the core study and each optional increment. For adoption, time separate single-probe cycles from stop to return and compare B minus A. Adding B to passive monitoring is a third comparison and needs aligned ordinary cuts. Neither adoption cost equals the cost of running the whole study.

## Two-semester handoff

| Stage | Machining and metrology | Acquisition and software | Modelling and analysis | Review decision |
|---|---|---|---|---|
| 1A · Prepare | Sketch stock, check optics and inspect edge supply | Join a dummy image and trace to a visit | Reproduce baselines and draw folds | Lab access and safe envelope confirmed |
| 1B · Pilot | Assess order, repeatability and probe wear | Verify clocks and measure occupied time | Complete cost range and freeze acceptance rules | Supervisor accepts the [decision sheet](measurement-decision.md) and an independent reviewer checks the design |
| 2A · Collect | Interleave approved speed cohorts | Reconcile original keys and missing records | Lock analysis and exclusions before opening test errors | Sufficient inserts, common wear range and visits |
| 2B · Evaluate | Check exceptional profiles blind | Reproduce data joins and channel coverage | Deliver six gains, both speed means, label and cost comparisons | Independent check and supervisor interpretation, including a negative or unresolved result |

Use three pairs if six people are available. Assign the same responsibilities explicitly for a smaller team. If time is tight, drop optional channels first. If calibration or paired geometry fails, return to the supervisor for an optical agreement study before consuming main inserts.
