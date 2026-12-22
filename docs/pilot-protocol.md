# Mechanics-led pilot for paired turning probes

**Proposed for supervisor approval.** This worksheet extends the [LaTeX proposal](research-proposal.tex). Use the supervisor's approved lathe, tooling, speeds and stop criteria. Keep measured records under local `data/`.

## Separate the history that creates wear from the setting that observes it

Production speed and accumulated exposure can change both the wear geometry and the initial thermal state. Within a checkpoint, observation speed can change chip formation, mean cutting force, rubbing at the flank, spindle-order vibration and the one-revolution delay through which surface waviness feeds back into the cut. The acceleration seen by the sensor is the forcing as filtered by the insert–holder–machine–workpiece dynamics. A common observation speed controls one input to this chain. It leaves a possible contribution from heat history, deposits, wear shape and setup dynamics. [Turning force comparator](https://doi.org/10.1115/1.2896379) · [Lathe dynamics measurements](https://doi.org/10.3390/app132312611) · [Measured turning temperature](https://doi.org/10.3390/met14111292)

Within the pilot, keep grade, bar heat/lot and material condition, insert SKU/grade/lot and mounted orientation, tool overhang, coolant state, probe geometry, last surface preparation and the sensing path fixed. Record actual material and declared hardness or material condition. Match pre-turned land diameter and axial location relative to the chuck/support as closely as feasible. Balance A/B labels across lands and order within each speed; if the lands must be visited in one order, keep same-speed repeats to bound the combined position/order effect. Keep the insert seated from A to B.

## Match removal and compare measurement time separately

Let n be actual spindle speed (rev/min), D the measured cutting diameter (mm), N the chosen cutting revolutions, f the feed (mm/rev), and ap the radial depth (mm). For a steady longitudinal cut:

| Quantity | Calculation |
|---|---|
| Cutting speed Vc (m/min) | π D n / 1000 |
| Engaged axial length (mm) | f N |
| Engaged time (s) | 60 N / n |
| Nominal stock removed (mm³) | (π/4) [D² − (D − 2 ap)²] f N |
| Tangential mechanical power (W) if cutting force Fc is known | Fc Vc / 60 |
| Nominal tangential work (J) at constant Fc | Fc π D N / 1000 |

These relations assume constant diameter along the land and that the counted revolutions are in the matched engagement. Use the same measured-diameter geometry and feed per revolution in both cuts. Inspect the diameter across the lands, log commanded mode and measured or controller-reported RPM, and segment acceleration and engagement transients away from analysis. Record the full elapsed time and stock for cost, including motion, speed changes, settling and any lead-in. Rotor order k lies at k n / 60 Hz when speed is steady; fixed structural bands and speed-linked orders should be distinguished. [Metric turning formulas](https://cdn.sandvik.coromant.com/files/sitecollectiondocuments/services/metal-cutting-e-learning/formulas-and-definitions/formulas-and-deinitions-for-turning-metric-enu.pdf) · [Haas lathe operator manual, speed-mode section](https://www.haascnc.com/content/dam/haascnc/en/service/manual/operator/english---lathe-ngc---operator%27s-manual---2025.pdf#page=423)

**Arithmetic example, independent of the lab machine.** Let D = 50 mm, ap = 0.5 mm, f = 0.10 mm/rev, N = 40 and hypothetical Fc = 300 N. Each analysed segment covers 4.0 mm axially and removes about 311 mm³. At the assumed constant Fc each does about 1.88 kJ of tangential work. They differ in net power and time:

| Vc (m/min) | n (rev/min) | Engaged time (s) | Nominal 1/T frequency spacing (Hz) | Mechanical power (W) |
|---:|---:|---:|---:|---:|
| 120 | 763.9 | 3.142 | 0.318 | 600 |
| 180 | 1145.9 | 2.094 | 0.477 | 900 |

Work equality in this example comes from the assumed common force and travel. Heat into the tool and local edge temperature depend on how cutting work is dissipated, the rate it is supplied, contact conditions and cooling. No force or temperature readings are assumed for our apparatus. The pilot records timing and uses it to assess sensitivity.

For intuition, assume one lumped thermal capacity C, one heat-loss conductance G and a fixed heat fraction η into the tool. During constant power P, the excess temperature θ evolves as C dθ/dt = ηP − Gθ, with τ = C/G. At equal work E = P T, the heating contribution to the end-of-cut temperature is (ηE/C)(1 − exp(−T/τ))/(T/τ), plus the initial-state term θ₀ exp(−T/τ). The dimensionless heating factor is 0.787 at T/τ = 0.5 and 0.704 at T/τ = 0.75. Thus matching work would still leave a duration effect in this simplified model. The tool's actual heat fraction, time constant and edge temperature are UNKNOWN. In real cutting the spatial heat field and boundary conditions may vary during the pair. [Measured transition in oblique cutting](https://doi.org/10.1115/1.4038140)

## Choose common inspection landmarks

Use the [matched-output and power checks](../knowledge/reviews/output-and-energy.md) to plan measurement timing. Keep the fresh-edge image, an early usable checkpoint and a later common output within the existing visit budget. Choose feasible amounts in the separate pilot. The two volumes in the public test are examples only. Record actual diameter and travel by segment, previous diagnostic passes, elapsed cutting time, interruptions, coolant and timing. For the same edge compare width already present at the early checkpoint with width added later. Preserve complete-grid mean VB as primary. If the grid resolves it, retain the maximum and its lateral coordinate separately. Treat ties, obscured stations and registration errors explicitly.

Use existing read-only spindle telemetry only if permitted and defined. Check units, rate, smoothing, matched-RPM idle readings, thermal state and alignment first. Specify a separate held-insert comparison against exposure and vibration before evaluating incremental benefit. The one-setting inverse check does not validate a power-based wear label.

## Match the recent cutting history

The [thermal timing check](../experiments/thermal-history-equivalence/runs/2026-12-19-01-pause/REPORT.md) moved a single pause while holding total contact time, absorbed heat, removal, idle time and the final wait fixed. In a one-state model the difference at the first probe persisted across several cooling rates. The [illustration](../experiments/thermal-history-equivalence/runs/2026-12-19-01-pause/timing.svg) also shows why a very fast or very slow state may give little difference. These are reasons to preserve timestamps. They cannot calibrate a dwell, predict wear or show that heat caused a vibration change.

**During acquisition**, store a start, stop, contact flag and coolant state for every production and diagnostic segment on the same clock as the sensor. Keep interruptions, including imaging and feed holds. For each first probe, derive the final wait since production stopped, the duration of the last uninterrupted production cut and the gap before that cut. Distinguish an uninterrupted history from a missing timestamp. Keep earlier segments for multi-pause histories.

**Before opening errors**, compare recent histories by speed, order and wear stage. On same-speed repeats compare early and late windows within comparable histories. If too few comparable visits remain, report that limitation and retain the full primary comparison. Do not fit a time constant using held-out errors. A measured holder temperature and an inferred temperature at the cutting edge describe different quantities.

## Pilot sequence and decision gates

| Check | Minimal pilot action | Decision |
|---|---|---|
| Kinematics and mounting | Assign equivalent lands; physically check D and the reference to the chuck/support; log RPM and axis locations while checking both modes. Record one non-cutting spectrum at each speed, with normal mounting and coolant state if feasible | Identify spindle-synchronous peaks, runout and invalid speed transitions before choosing features. Compare idle spectra for diagnosis; keep signal subtraction outside the main protocol unless validated |
| Thermal and order sensitivity | At representative wear levels counterbalance AB/BA. Record production disengagement, each probe engagement/disengagement, exact inter-probe interval and coolant state. Compare preselected early and late steady windows. If budget permits, repeat a common-speed cut at two preplanned safe delays in a separate pilot block at comparable optical wear and inspect the difference against the same-speed repeat variation | If order, elapsed interval or within-cut drift explains the apparent gain, standardize the timing or report the dependence. This diagnoses state sensitivity without assigning a measured edge temperature |
| Wear changed by probing | Image before and after a representative in-seat probe pair. If imaging requires reseating, bracket a separate pilot block, log interruption and account for no-cut reseat/reimage variation. Only add an inter-probe image if it preserves seating and timing, or treat its sequence separately | Freeze a wear-change tolerance. Bound change at the audited states against the measurement uncertainty. Redesign or flag unresolved when that uncertainty can hide a practically meaningful change |
| Label repeatability and morphology | Take a scale reading at the same magnification and viewing geometry. Blind rereads of the same image estimate annotation repeatability. No-cut reimage/reseat pairs estimate the wider measurement contribution. Use a fixed main flank-wear zone with an unworn reference. Preserve the lateral profile, local maximum and images before any cleaning | Main response stays mean VB. Report notch, suspected deposit, crater and chips separately, and withhold the mean for a failed datum or even one unresolved station. Never apply cleaning or scrape away deposits between A/B |
| Common valid envelope | Run representative stable cuts at all speeds; record clipping, obvious contact anomalies, unstable segments, insufficient steady revolutions and unreadable images | Freeze quality rules before main measurements. Report invalid pairs and cause by speed, order and wear stage. Restrict comparison to a common reliable wear range as a separately specified sensitivity check |
| Cost and budget | Time production-stop to first eligible probe, each engagement, changeovers, return to production, imaging and consumables separately | Record incremental reference-versus-production visit cost as well as both full visit costs. Project total machine time and physical stock from the pilot |

For the optical gate, use a signed measured change ΔVB. If a defensible uncertainty bound UΔ is available from paired repeat measurements, a conservative local acceptance screen is |ΔVB| + UΔ ≤ εwear for the audited pairs. εwear must be set before the main study. Report the measurement repeat sample count and what the bound covers. Agreement across audited pairs does not establish unchanged wear under all future visits. [Optical wear zones and procedure](https://doi.org/10.3390/sym14030469) · [Morphology observed in dry SAE 1045 turning](https://doi.org/10.1155/2013/519686)

**Allocate the paired sequence in the pilot.** Let A be the matched cut at production speed and B the matched cut at reference speed. When both lands can be visited in either order, use all four allocations below in each complete four-visit group. First randomize AB and BA once each within each successive pair of visits. For the first pair, draw the first land independently for AB and BA. In the next pair reverse that land for each order. This preserves adjacent order balance while crossing order with first land every four visits. A final two-visit block balances order alone. If access forces near-first or far-first visits, balance the two permitted allocations and interpret the same-speed control as a joint order-and-position check.

| Allocation | First cut | Second cut |
|---|---|---|
| 1 | A near | B far |
| 2 | B near | A far |
| 3 | A far | B near |
| 4 | B far | A near |

For a requested maximum spacing Δf in Hz, the faster eligible speed needs at least n/(60 Δf) steady revolutions. Compare the implied feed travel with available land. This is a planning bound for a nominal frequency grid. Windowing and transients affect how well adjacent components can be resolved. Report cumulative probe distance as a fraction of total in-cut distance to show how the intervention contributes to wear history.

## Signal and prediction plan

- Use a small frozen core feature list. RMS from steady windows is a simple comparator. For rotational content, report an order-based feature when angle or sufficiently stable RPM can be established. Use fixed-Hz bands only where they are resolvable at both speeds and justified by the pilot. With an actual angle record, resample by angle for order analysis; with steady actual RPM alone, report the limited speed-normalized approximation. Keep stationary impact/ANSYS results as setup checks.
- Equal revolutions match nominal engagement exposure and support order comparisons. As a pre-specified robustness analysis, recompute core features using the same duration inside both steady segments and common attainable spectral resolution. Freeze window choice before main results. Treat large chatter-like bursts as a recorded validity or sensitivity question under the frozen rules. Show whether data-quality exclusions are speed dependent.
- Keep the production exposure and all diagnostic exposure in separate histories. Compare a median and time-and-settings baseline using information available at the checkpoint. A secondary cumulative cutting-distance baseline uses the measured D/n history and counts past probes explicitly. With fixed f and ap, volume and cutting distance may be nearly redundant; avoid splitting credit over collinear features. Fit and standardize using the training inserts only.
- Evaluate the reference and matched production branches on identical valid pairs at each held-out production speed. Report near-threshold/high-wear signed error if the pilot establishes that range. Use the paired edge-level estimate and check for order, timing, diameter and morphology imbalance. Avoid attributing an entire speed effect to a single wear mechanism without material evidence.

### Can training on two observations improve a single estimate?

**What would reopen H3?** In the [paired training simulation](../experiments/paired-training-transfer/runs/2026-12-22-01-contrast/REPORT.md), the upper limits on single-trace gain fell below 2 µm against both controls at both held speeds. Keep H3 secondary. Revisit it only if pilot measurements support stable sensitivity and offsets within the required error budget. The primary analysis compares A and B as alternatives for a single observation.

For the [secondary question H3](../knowledge/reviews/paired-mechanics.md), use the existing A and B visits. Preserve one pair ID and signed order, actual rotation, diameter, overhang, chip width estimate, contact times and identical stable windows. Use pre-pair optical width as the target. Include equal-speed repeats, idle recordings and an independently checked stationary response where approved. Use separate pilot edges to check changes after a pause. Record instrument lag and coolant state. A [two-window check](../experiments/pause-wear-separation/runs/2026-12-22-01-cooling/REPORT.md) confused settling with cooling even with a lagged proxy. Record wait start, contact, steady window and release on the same clock. Standardize waits. Require an independent change in heat at matched waits with settling controlled before attributing the response to temperature.

**What would a second reading cost?** The [break-even calculation](../knowledge/reviews/paired-mechanics.md#when-do-two-speeds-beat-a-repeat) assumes equal covariance across pairs. Check AA and BB repeatability separately from AB and BA on approved pilot records, if available. Match wear stage, geometry, contact and order. Estimate residual covariance after removing the wear trend within training tools. Correlation between raw signals can arise simply because both track wear. Use uncertainty on the slope ratio and residual correlation. If their ranges overlap the boundary or covariance differs by policy, defer a policy decision. No extra passes are authorized by this calculation.

**Two interpretation limits.** [Damping corrections](../experiments/damping-speed-contrast/runs/2026-12-22-02-modal/REPORT.md) can retain a sign while missing the accuracy target. Use measured RPM, monitor mount changes and retain an empirical log RMS comparator. If force is available, score it on the same visits as vibration. Require an independently bounded chip contribution and contact geometry before calling the measured reaction a [flank load](../experiments/flank-load-identifiability/runs/2026-12-21-01-load/REPORT.md).

A [two-edge study](../knowledge/cards/nouioua2026modal.md) found a second feature near the bending peak on one axis. Preselect the axis from the pilot and record adjacent peaks. [Operational modal analysis](../knowledge/cards/kim2019operational.md) also targets stability. Distinguish a dimensionless damping ratio from a damping coefficient in N·s/m. A fitted ratio alone does not establish the coefficient. Record repeat spread of an individual A signal across setups as well as within-pair differences. A common mounting offset can disappear from the latter and remain in the one-trace estimate.

Before the main study, freeze a frequency band and uncertainty limits for the candidate mode, forcing spectrum and delay correction. If plausible changes reverse the damping contrast, keep the preselected vibration feature and drop the physical interpretation. Hide B, held optical widths and future events from the A estimator. Keep a separate blinded table for scoring. Report the A-first subgroup and the cost of obtaining paired training examples. This analysis cannot establish the benefit of eliminating B for an entire tool life.

### Optional measurements on the same visits

Use the [campaign rules](turning-campaign.md#rules-for-the-two-comparisons-using-the-same-cuts) if a channel comparison is feasible. Record channel ID, clock offset, bandwidth, units, calibration, valid window, missing reason, setup time and cost. Keep eligibility flags per channel. Hold the optical target and base inputs fixed. Leave the primary paired sample unchanged if an optional trace fails.

At each probe, record when a failed signal becomes detectable. Test the fallback on the recorded time line. If it needs the optical answer or information from the next cut, it cannot support a live prediction. For the [matched comparison](turning-campaign.md#how-to-judge-an-extra-sensor), require valid A and B signals on the same visit for both channel sets. Record eligible and retained counts at late wear. A blank late score means there is no usable estimate.

Collect each planned optical profile. The sparse-label test hides selected training measurements offline. Store masks, fold, source anchor IDs and interpolated widths in derived records. Preserve every original reading and exclusion.

**Keep three speed fields distinct.** Record the requested cutting speed, the RPM implied by the actual diameter and the independently observed RPM trace. Where available, store controller target RPM separately. [Kaye's finish-turning work](../knowledge/cards/kaye1993spindle.md) used small measured changes as a signal. If the pilot can resolve speed variation, compare steady loaded RPM with a matched no-cut trace and record controller filtering. A change in the observed signal may carry information about load. Keep it separate from the assigned A/B setting and compare models with and without that input before drawing any interpretation.

## Local record structure

| Grain | Minimum columns or file contents |
|---|---|
| Insert or trajectory | Insert ID, edge ID, workpiece grade/heat, condition or hardness, coating/grade/lot, holder/overhang, sensor axis/location and mount check, coolant, assigned production speed |
| Checkpoint | Checkpoint ID, prior production time and engagement count, prior probe time and exposure, preceding operation end, reference settings ID, optical image IDs and pass IDs, validity reason |
| Pass | Pass ID, checkpoint ID, order and land ID, D/f/ap, commanded mode and actual RPM series or summary, shared clock origin, start/engage/settle/window/disengage timestamps, sample rate, calibration, raw signal path and invalid flags |
| Wear image | Image ID, checkpoint and phase, reference position, scale and magnification, primary mean VB in mm, local maximum/profile, labels for visible edge loss and deposits, operator/reading ID and review |
| Cycle cost | The timestamps covering production stop, preparation, speed changes, probe cuts, recovery and return, removed volume or measured stock used |

Advance beyond pilot only after the supervisor accepts timing, microscope repeatability, stable cut settings, a useful common wear range, and an overhead limit. Record the minimum usable independent inserts per cohort and valid visits per insert, anticipated late-wear coverage, and time and stock limits in the main plan. Assign each failure a bounded follow-up or fallback. If capture is constrained, prioritize raw vibration, synchronized RPM and time, matched geometry, and the calibrated optical label. [Study gates](study-gates.md)

## Measurement and order amendment · 12 December 2026

Use [the decision sheet](measurement-decision.md) with the worksheet above. Freeze the pre-pair optical mean VB as the common target for the proposed comparison, subject to supervisor approval. Preassign AB or BA at random within adjacent two-visit blocks on each insert, once each per block. Record assigned order, actual order, first land, third-feature return error and the reason for any missing paired observation. Keep aborted blocks visible.

Report the paired, first-position and passive contrasts separately. Use common elapsed duration for the fixed-Hz peak comparison. Use equal revolutions to match exposure and examine rotation-linked features. These two controls answer different questions. The 5 µm margin and 3 µm change used in the desk calculation are illustrative only.

## Prepare the assignment and image index

After the supervisor approves the pilot, assign real edges to anonymous slots and lock the exposure schedule and land constraints. For example, the following creates a private example with two edge slots and eight scheduled visits per edge. It issues no machine commands.

```powershell
py -3.12 scripts/pilot_schedule.py example-pilot --edges 2 --visits 8 --land either
```

- The [generator](../scripts/pilot_schedule.py) writes a new `data/meta/<run-id>/` folder. Select `near` or `far` for a fixed first land. Each slot represents one independent insert with one edge. Production speed and exposure times belong in the locked local slot and visit ledger. This program only allocates within-edge order and first land.
- Preserve `allocation.txt` with its seed and SHA-256 and the original `assigned.csv`. Record actuals in a separate copy. Reserve a post-image ID even when only selected pilot pairs will be bracketed. Mark each phase as acquired, missing, unusable or unplanned. Link the pre-image, both pass IDs and the clock event before closing a visit. Log actual order and land even when interrupted.
- Readers receive randomly ordered images under the blind IDs, with timestamps and other revealing metadata hidden on review copies. Keep the original images, key, seed and visit map private. The assignment list itself reveals order and is unsuitable for readers.
- Keep every scheduled row. Predefine how to handle camera failures, aborted blocks and partial pairs. Do not redraw after seeing readings. Four deliberately incomplete triplets gave wrong matches in the [image challenge](../experiments/morphology-and-wear-label/runs/2026-12-12-05-missing-mate/REPORT.md). Quarantine a disputed file instead of filling a missing slot by visual similarity.

## Read a fixed zone under blind IDs

A reader who skips an obscured station changes the part of the edge being averaged. [The turning evidence](../knowledge/reviews/wear-boundary.md) gives no general correction for that change. The following is a proposed control for supervisor review.

**Before reading.** The team fixes the main flank zone, the orientation, a calibrated scale, the datum return tolerance, the number of equally spaced positions and a numbered station map on the fresh edge. Use the same positions in the same order at every visit. Measure perpendicular to the original edge. Preserve the map, scale checks, return residuals and reader identities in the private calibration record. The tool below checks the record structure. The reader still has to check the geometry.

**For the coordinator.** Preserve `assigned.csv` and `allocation.txt` as generated. Enter observations on a copy named `actual.csv` alongside them. Keep all rows and all original assignment fields. Resolve the identity and status of each image before preparing reader sheets. For both `pre_status` and `post_status` use `acquired`, `missing` or `unusable`. Only a post image can be `unplanned`. Explain unavailable views in the local ledger. Mark a disputed link unusable until resolved.

```powershell
py -3.12 scripts/wear_readings.py example-pilot --stations 5
```

Five stations illustrate the syntax. The pilot must determine the grid. The [local reader tool](../scripts/wear_readings.py) checks the saved assignment digest, visits and image IDs. It creates `optics/index.json` and `optics/blind.csv` once under the run folder. Keep the index private. Supply each authorized reader only a separate copy of the blank sheet, metadata-stripped review images in blind-ID order and the calibrated station map. Blind IDs are pseudorandom. Do not show sequence, condition, phase or predictions. Use a distinct reader code for each independent return. Log the code privately.

| What the reader sees at a station | `boundary` | `width_mm` |
|---|---|---|
| Both boundaries identifiable and geometry accepted | `visible` | Nonnegative width in mm, with a decimal point if needed |
| Material or another object hides the boundary | `hidden` | Blank |
| The reader cannot choose a defensible boundary | `uncertain` | Blank |
| The independent reference or return check failed | `datum-failed` on every row for the image | Blank |

Every row also needs `suspected_deposit` set to `yes`, `no` or `unknown`. A visible width can coexist with a suspected deposit. Retain every ID and station, including unresolved ones. A zero means a measured zero. Record any chip, notch or other reason separately with the same blind ID. Do not clean between the cuts.

**After independent readings.** Save each completed copy as `optics/<reader-code>.csv`. For example, after receiving `optics/r1.csv`, the coordinator runs the following command locally.

```powershell
py -3.12 scripts/wear_readings.py example-pilot --reader r1
```

The result `optics/r1-summary.csv` preserves one row per scheduled phase, including every missing or unplanned image. `pre_mean_mm` supplies a candidate primary reading only when **all** stations are visible. `post_check_mm` is reserved for assessing change. The peak is the largest sampled width on a complete grid. A single `yes` marks a suspected deposit. Otherwise any `unknown` keeps the flag unresolved. Only an all-`no` profile enters the sensitivity subset with no suspected deposit. Retain the original sheets and summaries. Use a fresh code for a corrected return and document why.

**Before scoring.** Freeze the independent reading and disagreement rule, signal quality criteria and minimum usable counts. The summary is one reader's record. It cannot authorize a trial, adjudicate disagreement or establish signal eligibility. Keep a count from scheduled visits to acquired images, complete pre-profiles and eligible pairs by speed, insert and assigned order. Keep wear stage unknown when unavailable. Compare all predictors on identical eligible visits. With the same fitted models, repeat the comparison on the prespecified all-`no` subset and report the resulting coverage. If an insert or speed disappears, flag that loss and limit the interpretation. This check cannot isolate a causal effect of deposits.

### Can the grid see a local maximum?

Keep the main fixed-zone mean and its blinded rereads. Use this optional check on **retired edges** before considering any claim about maximum width. A maximum of a few readings is a sampled maximum. Label it that way unless there is evidence about the missed width between points.

1. Independently register a dense flank profile in the same zone, with a second reader and a no-cut repeat. Mark scale, resolution, boundary ambiguity, chips and deposits. Keep partial profiles. Report how often no usable reference exists. A full mask can still be wrong at its edge. Compare the [three-profile turning measurement](../knowledge/cards/xiang2026optical.md) and the [dense gear-tool method](../knowledge/cards/kamratowski2026masks.md) as distinct processes.
2. For a zone of positive length L, sort the lateral stations. Compare both end gaps with half the widest internal gap. Call the largest of these distances r. If the registration error is at most e in the same lateral units, a peak can lie up to r + e from the nearest reading. Ten nominal midpoints give r = L/20. Even perfectly repeated measurements at five midpoints give r = L/10. A band with half-width at or below the gap can escape detection. A bound on missed **height** additionally needs evidence about the shape or slope of the profile.
3. Hide the dense trace while choosing locations. Compare five midpoints read twice, the [two offset passes](../experiments/wear-grid-offset/runs/2026-12-14-01-sampling/REPORT.md), a shifted second pass only and a single ten-midpoint pass. Score the layouts on identical traces first. Then randomize the reading order on separately held edges and measure real time, including positioning and rereads. A common registration makes the symmetric pair and ten midpoints identical in location.
4. Before scoring, define acceptable peak miss, mean error, flat-control excess and reading time with the supervisor. Report signed mean errors, worst missed peak, early and late wear separately, the positions of ties and the largest apparent peak on a reference with known flat width. Keep results by insert. Distinguish measurement repeatability from variation across positions.

**How many sites would a given width tolerance need?** This conditional derivation is separate from the finite test. Let W(s) denote width at lateral coordinate s. Suppose an independently justified bound G satisfies |W(s) − W(t)| ≤ G |s − t| everywhere in the zone. Use mm for both coordinates. Let u bound the absolute error in each width reading and e the lateral positioning error, with each actual reading still inside the zone. Let M be the true maximum and m the largest reading.

- Take the nominal site nearest a true maximum. Its actual position is within r + e. Its measured width is therefore at least M − G(r + e) − u. No measured width exceeds M + u. Together, **−u ≤ M − m ≤ G(r + e) + u**.
- With N distinct sites, intervals of radius r around the sites must cover the zone. Their combined length is at most 2Nr, so r ≥ L/(2N). Equally spaced midpoints attain this lower bound. Repeating a site helps estimate variation but cannot shrink the gap.
- For G > 0 and a desired upper bound B > u + Ge on missed width, choose **N ≥ ceil(GL / [2(B − u − Ge)])** midpoints. This suffices for M − m ≤ B under the stated simultaneous bounds on a fixed profile. To accommodate arbitrary shifts up to ±e without leaving the zone or clipping the readings, also require e ≤ L/(2N). If the count and positioning limits conflict, improve registration before promising coverage. If B ≤ u + Ge, the formula cannot certify a finite count. For G = 0 only the reading uncertainty remains.

Do not estimate a guaranteed G from the largest observed difference on a sparse grid. An unseen edge can be steeper. If jumps, optical blur, unknown position or deposits make these assumptions untenable, report a sampled maximum and test coverage against independent dense profiles. The team has no accepted G, e, u or B yet.

The [synthetic figure](../experiments/wear-grid-offset/runs/2026-12-14-01-sampling/sampling.svg) shows a failure at a zone end. Shifting only the second set left the opposite gap open. Neither the example width nor the assumed noise is a microscope specification. Defer the diagnostic until dense profiles and registration checks are available.

## Check the geometry across visits before allocating stock

**Hold the definition of cutting speed fixed.** Specify which diameter the controller or calculation refers to. Record incoming and outgoing diameters, radial depth, production and diagnostic commands and independently observed RPM on each pass. Preserve actual timed readings, sensor source, synchronization uncertainty and validity. Keep a missing tachometer reading missing. None of the public workbook's 687 listed RPM values supplies independent evidence of speed tracking because [all reconstruct from settings](../experiments/reference-speed-rpm/runs/2026-12-12-02-diameter/REPORT.md).

For the proposed B reference, set out each planned diameter by visit. Include across-edge variation in the planned range. Try to keep it narrow without changing the support, surface preparation, bar history or axial station. CAD can document the land and chuck locations. Charge preparation time, discarded stock and any extra bar to the feasibility budget. Repeatedly reducing one bar may change both dynamics and the available rotational range.

For order k over T seconds, an allowable shift of one frequency spacing gives a full RPM span W = 60/(kT). If H and L are the highest and lowest exact-target RPMs from local diameter, the minimum symmetric fractional Vc allowance is max(0, (H − L − W)/(H + L)). This is an ideal lower bound, with separately adjustable steady RPM at each visit. [Derivation, examples and controls](../experiments/diameter-order-budget/runs/2026-12-12-01-feasibility/REPORT.md)

```powershell
py -3.12 scripts/rotational_margin.py --panel experiments/reference-speed-rpm/runs/2026-12-12-01-rotation/rotation.json
```

The optional `--geometry D_MIN D_MAX VC` arguments accept mm, mm and m/min. The fifth order, four-second window and 2% tolerance are examples only. Select orders from independent pilot observations, justify the steady window and freeze the acceptable movement before scoring. This calculator gives no operating authorization.

| When | What to record | Consequence |
|---|---|---|
| Before preparing lands | Reference diameter convention, range across scheduled visits, allowed Vc deviation, relevant order and usable duration | If both limits cannot hold, narrow the geometry if practical or explicitly separate fixed-Hz and rotation-linked analyses. Keep the approved cutting envelope. |
| At the visit | Start and end diameter, actual RPM trace, matched geometry and steady window | Check tracking from the trace. Compute actual kT(max n − min n)/60 between visits and inspect within-window changes separately. |
| During analysis | Training and held-out RPM ranges, visits outside the training range, order features and exclusions | Preserve out-of-range errors. Repeat with rotation-linked features removed on identical visits. Report whether the apparent advantage depends on those features. |

The [CT019 example](../experiments/reference-speed-rpm/runs/2026-12-12-01-rotation/REPORT.md) is a warning about extrapolation. Adding RPM to elapsed cutting time increased held-out maximum-wear error for that edge. It leaves the effect on mean VB with actual vibration unknown.

### Check whether an observed order can reach a structural peak

A rotating feature can move in frequency as the diameter changes. The bar can also change its bending frequency. [Li et al.](../knowledge/cards/li2023vibration.md) found a support-dependent trend. [Stepan et al.](../knowledge/cards/stepan2017chatter.md) show why an evolving workpiece shape matters. A stationary holder peak is a competing explanation.

1. Use independent pilot recordings to identify a repeatable spindle harmonic and a nearby structural peak. Document the measurement direction, overhang, support, diameter profile, measured RPM and frequency uncertainty. Agree on the band from repeat observations and usable resolution. If no relevant order is present, the calculation alone gives no reason to add a test.
2. For a uniform unloaded shaft at constant surface speed, let **q₀** be the harmonic frequency divided by the initial peak frequency at the largest diameter and **r** the smallest diameter divided by the largest. Under the [fixed-support model](../experiments/order-mode-crossing/runs/2026-12-14-01-diameter-sweep/basis.md), the ratio stays between **q₀ and q₀/r²**. Compare this full interval with the agreed band around 1. Allow for measured uncertainty. A clear gap rules out this particular coincidence within the assumptions.
3. If they overlap, the screen cannot decide. Compare repeatable stationary responses at both ends of the proposed diameter range where feasible under the lab procedure. Check actual in-cut spectra separately. For stepped stock, changing support or preload, or appreciable tracking error, use observations at the actual geometries. Mark unresolved peaks explicitly.
4. Freeze the feature choice before main trials. If a suspect band is retained, predeclare a second comparison without it in **both** A and B on the same held-out visits. Report the change in paired mean-VB error gain in mm and the time required for extra checks. Preserve all visits and report exclusions. A change after removing the band identifies dependence on that feature. It cannot by itself identify the physical source.

The [reviewed calculation](../experiments/order-mode-crossing/runs/2026-12-14-01-diameter-sweep/REPORT.md) found **no shared buffered change** in two narrow example ranges. Orders 1–5 stayed outside even the widest example band. The 19th order and 2% band were model examples. Keep this check conditional on a measured feature.

## Freeze sensor-free controls before scoring

On each training fold compute a weighted median with equal total mass per insert. Fit two separate single-feature lines on accumulated cutting time and on accumulated nominal travel. Form the latter by summing Vc × engaged seconds / 60 over **past** segments, including diagnostic cuts at their own speed, keeping production and diagnostic subtotals. Never multiply the latest speed by the entire mixed history. Use only information available before this visit's pair.

Keep the time-and-settings ridge as the shared exposure model. Train the A and B extensions with the same settings and capacity, differing only in which branch supplies the vibration features. Fit all centering, scaling and model choices within the training inserts. Keep every method's error at each held speed on the same eligible visits. Report training coverage and extrapolated errors.

**Proposed practical gate.** In addition to the supervisor's useful gains over A and the exposure ridge, require B to improve on the training median at each held-out speed for an adoption claim. Report both simple lines as fixed comparators. Keep a speed-specific scientific result even if adoption fails. In the [workbook stress test](../experiments/time-or-distance/runs/2026-12-12-01-held-speed/REPORT.md), time and distance reversed rank and both lost to the median. Its four test parents and maximum-width labels cannot set a practical threshold for this study.
