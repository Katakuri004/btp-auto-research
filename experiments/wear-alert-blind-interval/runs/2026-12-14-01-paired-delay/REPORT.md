# Can a more accurate wear estimate give a later warning?

## Scope and provenance

**Yes in these constructed histories.** Twelve ordered pairs passed the predeclared test, including five that passed two additional alert levels. The result demonstrates a possible failure of average error as a decision metric. No insert was cut, no real prediction model was tested and the example levels are unrelated to any machine stop limit.

[Registered design](plan.json) · [Independent design check](design-review.json) · [Calculator](../../../../scripts/wear_alarm.py)

A turning study used interpolation between measurements (C14). [Wan et al., preprint, §2.3](https://www.preprints.org/manuscript/202611.2487) distinguish estimation before the next measurement from reconstruction afterwards. Our test keeps forecasts fixed and asks what can be concluded without choosing an unobserved event time. We use no observations from those studies.

## Method and quality checks

Use nine equally spaced visits, numbered 0 through 8. In micrometres, the three synthetic wear histories are 40 + 20i + c i(8 − i)/4 at visit i, with c equal to −2, 0 or 2. For each of 125 fixed prediction curves add an offset to the straight line 40 + 20i. Vary each offset at visits 0, 4 and 8 over −16, −8, 0, 8 and 16 µm. Interpolate the specified offsets between those visits. Forecasts never use future measurements.

If the last observation below the level is at L and the first at or above it is at R, the first crossing τ lies in (L,R] under exact, monotone, right-continuous wear. For an alert at a the nonnegative delay is max(0,a − τ). Its lower bound is max(0,a − R) and its supremum is max(0,a − L). Linear interpolation selects one possible crossing only.

**Use the same crossing for both alarms.** If a and b are at or after R, their delay difference is exactly (a − τ) − (b − τ) = a − b. Comparing the ends of two independent intervals would allow two different event times for the same insert. An earlier-than-R alert is a false alarm here because decisions occur only at the common visits.

Evaluate all 15,500 ordered pairs. Require at least 0.002 mm lower mean absolute error (MAE) over nine visits and at least one full interval of extra delay across all three curves and all levels 0.108, 0.110 and 0.112 mm. Both alerts must occur and neither can be early. No sampled tools or independent replications enter this existence test.

Preflight returned `1117eddce98609e6cb041de7c4a24f22cb5ae6a4`. CPython 3.12.10 ran the exact calculation in 0.439 s including startup. No exclusions, fitting, randomness or additional packages. From the project root, use a fresh output directory.

```sh
python scripts/wear_alarm.py --out ../alert-replay
```

## Results

![At the central level, forecast 52 has smaller MAE but alerts one inspection later than forecast 5](alerts.svg)

The registered tie-break selected forecasts **52** (offsets 0, −16, 0 µm) and **5** (−16, −8, −16 µm). Forecast 52 is accurate near the ends but underestimates near the alert. At 0.110 mm the crossing is after visit 3 and no later than visit 4 in each history.

| Curve c | MAE 52 (mm) | MAE 5 (mm) | Alert visits 52 / 5 | Linear delay for 52, then 5 (intervals) |
|---:|---:|---:|---:|---:|
| −2 | 0.002444 | 0.007778 | 5 / 4 | 43/39, 4/39 |
| 0 | 0.007111 | 0.012444 | 5 / 4 | 3/2, 1/2 |
| 2 | 0.011778 | 0.017111 | 5 / 4 | 77/41, 36/41 |

**Without interpolation**, delay is in [1,2) for forecast 52 and [0,1) for forecast 5. The difference stays exactly one visit. Their absolute error sums differ by 0.048 mm in every history, giving a mean advantage of 0.005333 mm for the later alarm.

| Alert level (mm) | Early | At first confirmation | Later | No alarm | Qualifying pairs across curves |
|---:|---:|---:|---:|---:|---:|
| 0.090 | 15 | 95 | 15 | 0 | 22 |
| 0.108 | 35 | 65 | 25 | 0 | 12 |
| 0.110 | 25 | 75 | 25 | 0 | 12 |
| 0.112 | 15 | 85 | 25 | 0 | 12 |
| 0.130 | 25 | 85 | 15 | 0 | 22 |
| 0.190 control | 25 | 75 | 0 | 25 | Outside the test |

Alarm counts are per history among the 125 forecasts. They repeat because the confirming visit is identical across curves at each level. All three primary levels occupy the same gap. Moving the level to 0.090 and 0.130 mm changes the confirming visit to 3 and 5. Five pairs satisfied all five levels simultaneously. These are overlapping comparisons.

The stipulated exact crossing at 3.5 matched linear delay in all 125 controls. With the final optical reading present at 0.190 mm, 25 forecasts per history never alert by the horizon despite a confirmed crossing. Removing that reading makes the event right-censored in all 375 cases. Alarms remain recorded. A miss cannot be inferred from the missing label.

[All 2,250 scores](scores.csv) · [Passing pairs](pairs.csv) · [Counts](summary.json). Divide abs_sum_nm by n and by one million to obtain MAE in mm. Delay columns give bounds in inspection intervals, with max_delay a limiting value.

## Decision and next action

**Positive · advance an optional timing audit.** Keep mean VB prediction error as the primary endpoint. If an approved study level and enough held-out crossings exist, also report when each arm would have warned using only observations available then. Separate first-confirmation misses, early alerts, absent warnings and unresolved crossings. Preserve an identical clock and held-out cohort. With unequal spacing use actual exposure time.

Optical uncertainty, deposits, nonmonotonicity and measurement delay can break the bracket. Do not report a crossing time by filling gaps from later observations. A hypothetical alarm on recorded visits also cannot establish what would happen if an operator acted on it.
