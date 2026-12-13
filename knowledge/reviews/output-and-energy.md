# Where to inspect wear and what spindle power can tell us

**Exploratory screen, 13–14 December 2026.** These checks inform the [turning pilot](../../docs/pilot-protocol.md). The team has yet to approve a machine trial. Both results were independently recalculated from the same public sources. Replication on fresh inserts remains open.

## An early gap and a growth rate are different observations

In the [four C45 histories](../../experiments/equal-output-growth/runs/2026-12-13-01-matched-stock/REPORT.md), both fast edges already had higher maximum widths at 120 cm³ of estimated removal. The mean gap rose from 0.06681 to 0.09273 mm by 300 cm³ under nominal output and interval-end timing. One cross-pair reversed the average direction for **additional** width. The same pair reversed under both clocks and both geometry conventions (C91–92).

| Public edge | Vc (m/min) | VBmax added from 120 to 300 nominal cm³ (mm) |
|---|---:|---:|
| CT011_4 | 130 | 0.04488 |
| CT012_1 | 130 | 0.01040 |
| CT014_4 | 300 | 0.03186 |
| CT015_1 | 300 | 0.07527 |

The 70 observations come from four tool IDs, two per speed. Cross-pairs reuse those IDs. The output is calculated under full engagement, the wear timestamp is uncertain and a maximum can move along the edge. The [independent calculation](../../experiments/equal-output-growth/runs/2026-12-13-01-matched-stock/result-review.json) found the growth direction inconclusive. Temperature, entry effects, material differences and damage could all contribute.

Equal-volume endpoints already appear in [carbon steel](../cards/kummel2013turning.md) and [titanium](../cards/zhao2023titanium.md) comparisons (C88–90). In [hard turning](../cards/abbas2020wiper.md), different inserts supplied most length points (C95–96). The opportunity for our pilot is to follow the **same region on the same edge** and see whether a reference-speed observation helps at both early and later stages.

## What the electrical channel measures

| Verified source | Signal and label | What remains unresolved |
|---|---|---|
| [Han, abstract](../cards/han2025power.md), C80–81 | Longitudinal spindle power varies with wear. The exit-time observation concerns facing. | Current-only value, independent insert count, channel rate and gain over exposure are UNKNOWN. |
| [Cuppini, abstract](../cards/cuppini1990power.md), C82–83 | Spindle demand with thermal dependence of idle power | Drift on our machine and suitable idle timing are UNKNOWN. |
| [Gavahian](../cards/gavahian2023current.md), C84–85 | Controller current, air-cut features and remaining cycles | The two-minute file interval gives no waveform rate. The paper describes both 32 and 36 path counts. |
| [Jaen-Cuellar](../cards/jaen2021fusion.md), C86–87 | 5 kHz current plus stray flux, six inserts across two sweeps, area classes | One insert per class in each sweep and random windows cannot show unseen-insert width accuracy. |
| [Zhao, steel](../cards/zhao2020specific.md), C77–79 | Subtract standby, no-load spindle and pump demand and divide by removal rate. Group VB averages pre/post readings. | Direct transfer to a drive-current tag, total insert count and acquisition rate are UNKNOWN. |

In our [inverse calculation](../../experiments/energy-inversion/runs/2026-12-13-01-verification/REPORT.md), using measured specific energy gave 0.12091 mm at a reported 0.1420 mm. Absolute error was 0.02109 mm versus 0.01050 mm for the calibration median. Both exceeded the illustrative 0.010 mm limit. Varying printed values by half a final digit retained the ranking. The residual of −4.76% in energy exceeded the roughly 2.3% response to a 0.010 mm width change in that formula (C93–94). Retire the unmodified inverse for this purpose. A new sensor comparison would require new calibration.

## Five questions for the jury

1. **Is matching output novel?** It has precedent. Check prior art for a joint comparison of paired observation speed, fixed positions and early versus later intervals. Scope any contribution to the actual contrast tested.
2. **Do we know which mechanism caused the difference?** No. The next check is to retain the unworn view and a complete numbered profile at the earliest usable visit and at a later shared output. Log total interrupted contact and rest periods, including previous probes.
3. **Did the widest spot move?** Scalar VBmax cannot answer. The [held hypothesis](../../experiments/peak-location/hypothesis.json) needs repeated calibrated profiles, an unchanging reference, and a rule for ties and deposits. Compare changes in the maximum with changes at the original widest station. Selecting maxima creates a positive gap even under noise. Use the same selection on no-cut repeats and check spatial registration before interpreting movement.
4. **Could sparse readings miss a narrow patch?** The [equal-budget screen](../../experiments/wear-grid-offset/hypothesis.json) asks this first on simulated profiles. Keep mean VB from a complete fixed grid primary. A simulated improvement can motivate a measurement test only.
5. **Should we add a current sensor?** Keep the existing vibration comparison. If approved read-only telemetry exists, establish tag definition, units, native sampling, smoothing, synchronization, loaded and no-load intervals at matched RPM and thermal state. Test incremental value against exposure and vibration on the same held-out inserts. Stop if bandwidth, matching or independent coverage is insufficient.

[Search record](../search-log.md) · [Claim ledger](../CLAIMS.md) · [Study gates](../../docs/study-gates.md)
