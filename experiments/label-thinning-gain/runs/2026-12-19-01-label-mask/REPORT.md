# Does the timing of five inspections change the speed decision?

## Scope and provenance

[q-0005](../../hypothesis.json) tests whether a decision about the benefit of observing at reference speed B depends on the wear labels used to train the models. All histories were simulated. The [plan](plan.json) and [independent design review](design-review.json) were frozen at `d330a20eb0bdc990d56c32b50f0cb854a2a75624` and passed preflight. C14 and C103–104 motivate interpolation and inspection gaps. C46 concerns uncertainty in the evaluation label. Here every evaluation label stays fixed.

## Method and quality checks

Nine simulated inserts have eight visits each. Hold out the low-speed cohort, then the high-speed cohort. Each fit has six training inserts. Use every test reading on each of the three unseen inserts at the held speed. In each sparse arm retain five widths per training insert, removing **18 of 48** (37.5%). Retain visits 1, 2, 4, 6 and 8 for the even schedule, or 1, 3, 5, 7 and 8 for the odd schedule. Fit on those 30 rows alone, or restore training rows by linear interpolation within the insert.

Fit the same standardized ridge recipe to elapsed time, production speed and a sensor proxy for each observation speed. Hold the same random disturbance across A and B. A has a speed-dependent slope, while B is proportional to latent wear in the noiseless case with an intercept. The modelled B signal is deliberately favourable. The result cannot rank real accelerometers. Also fit an exposure ridge and training median on each arm.

For each held insert, take MAE(A) less MAE(B). Average the three gains equally. The example decision requires 5 µm. A guarded crossing also requires at least 3 µm change and both gains at least 0.5 µm from the threshold, with the numerical allowance in the plan. The positive criterion was at least one guarded interpolation crossing.

All 450 scenarios gave five rows each in [scores.csv](scores.csv) with errors in **mm** and no exclusions. Each includes three individual gains. The 90 linear-profile controls gave unchanged scores after interpolation. Fitting only retained rows crossed the margin in two linear cases for even and one for odd. All zero-slope-shift controls had zero paired gain. The synthetic grid uses repeated seeds and trajectories. These counts are sensitivity diagnostics, with zero independent physical inserts.

## Results

| Training method, 360 curved scenarios each | Crossed 5 µm | Cleared both guards | Largest absolute gain shift (µm) |
|---|---:|---:|---:|
| Fit on even schedule | 20 | 1 | 3.548 |
| Fill gaps in even schedule | 27 | 4 | 6.993 |
| Fit on odd schedule | 22 | 1 | 8.606 |
| Fill gaps in odd schedule | 7 | 0 | 4.482 |

Both interpolation schedules crossed the unguarded margin in six shared cases. No case crossed with both guards in both schedules. For the even schedule, 21 raw crossings occurred at low speed and six at high speed. For the odd schedule the counts were six and one. Only one interpolation case changed the sign of the gain, from −0.664 to +2.051 µm. Both values were below the 5 µm threshold.

**The four guarded changes were concentrated.** All arose at low speed with a +0.20 slope shift and eighth-power wear. Each moved from above to below the threshold while B still had lower error. One was noiseless and three used disturbance amplitude 0.04. No guarded interpolation change appeared at the other speed, opposite shift, fourth power or amplitude 0.12.

| Curvature fraction | Amplitude | Seed | Dense gain (µm) | Fill even (µm) | Fill odd (µm) |
|---:|---:|---:|---:|---:|---:|
| 0.5 | 0.04 | 101 | 7.219 | 4.008 | 6.054 |
| 1 | 0 | 0 | 10.273 | 4.358 | 7.997 |
| 1 | 0.04 | 101 | 9.209 | 4.299 | 7.620 |
| 1 | 0.04 | 202 | 7.960 | 4.105 | 6.989 |

![Largest guarded example and the two inspection patterns](inspection.svg)

The largest guarded change was 5.916 µm in the noiseless case. The three insert gains were 9.856, 10.273 and 10.691 µm with dense training and 3.987, 4.358 and 4.729 µm after even interpolation. All three crossed the margin. A error rose from 10.953 to 11.820 µm and B error from 0.680 to 7.463 µm. In the same comparison exposure MAE rose from 30.737 to 33.146 µm and the median from 27.974 to 28.301 µm. Fitting only the five even readings gave a gain of 11.124 µm. The dense gain therefore survived removing those rows in this example.

**Why this case is sensitive.** With unit trajectory multiplier, the chord from visits 6 to 8 predicts a width 37.161 µm too large at visit 7 for the pure eighth-power curve. The error equals 180 × [((6/8)⁸ + 1)/2 − (7/8)⁸] µm. Both offsets also change other visits, so the comparison cannot attribute the effect uniquely to visit 7.

## Decision and next action

Advance the two-mask audit. Keep all scheduled measurements and show both fitting approaches at each speed. Report absolute errors even if the margin decision survives. Use real exposure timestamps for interpolation. A projected reduction in training readings says nothing about the thermal effect of removing a physical interruption. Any deployment recommendation needs the full pilot controls and a threshold justified by the team.

Reproduce with `py -3.12 experiments/label-thinning-gain/runs/2026-12-19-01-label-mask/thinning.py experiments/label-thinning-gain/runs/2026-12-19-01-label-mask` using [thinning.py](thinning.py) from `678d3ea`. CPython 3.12.10 took 4.650 s within the script and wrote 383,080 bytes of CSV. No external dependencies, GPU or departures from the plan. See [result.json](result.json) for the recorded inputs.
