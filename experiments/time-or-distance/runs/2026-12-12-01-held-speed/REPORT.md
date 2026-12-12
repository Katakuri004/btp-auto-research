# Nominal travel helps at one held-out speed and hurts at the other

## Scope and provenance

**Inconclusive for a consistent travel advantage.** In this small public turning panel, the training median gave a lower absolute error than both fitted lines for every held-out parent and both timestamp conventions. This descriptive comparison with the median was a baseline check. The frozen directional question concerns time versus travel.

The [ExtraDrey workbook](https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/e57d3e95-a8f7-4794-a306-94ca4af93fcf/content) was checksum-verified as `6c44272f394817e4ded071127828b020cb9dbff54a6628c3801c1f60ae9feebb`. Use all 95 positive VBmax rows in C45, f 0.25 mm/rev, ap 1.6 mm, setup SE004, batch C2839 and CNMG160608-MM5. The [earlier screen](../../../../knowledge/reviews/extradrey-coverage.md) documented the lack of three independent parents at each speed. This test examines baseline behavior under that limitation.

## Method and quality checks

Preflight returned `37df6c7f1e4a8ceafde3d0183bf6a70df2a0aa18`. Ran `python knowledge/reviews/extradrey_exposure_axis.py data/public/extradrey-v1/workbook.xlsx` with CPython 3.12.10 in 0.38 s. All 687 keys were unique, times valid and parent IDs disjoint across speeds. The low-speed fold holds out 57 visits on CT011 and CT012. The high-speed fold holds out 13 on CT014 and CT015. Both train on CT013 at 230 m/min (25 visits, two edges) and both parents at the other extreme.

Use the same weighted affine regression with intercept, slope constrained nonnegative and predictions floored at zero. Compare cumulative end time R in seconds with Vc R/60 in nominal metres. Refit both models with start time Q. Fit a weighted median on training targets as a control. Each training parent has equal total weight. Each of its visits shares that weight equally. Average the MAEs of the two test parents equally within speed. All out-of-range observations remain scored. No model selection. [Per-fold evidence](errors.json)

## Results

Errors and gain in mm of workbook **maximum** flank wear. Gain equals time MAE minus travel MAE. Positive favors travel. Outside counts show visits beyond training exposure bounds for time / travel. The two clock conventions reuse the same observations.

| Clock | Vc (m/min) | Parent | Visits | Median | Time | Travel | Gain | Outside |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| R | 130 | CT011 | 21 | 0.05816 | 0.10424 | 0.06033 | 0.04391 | 5 / 1 |
| R | 130 | CT012 | 36 | 0.08413 | 0.19074 | 0.12693 | 0.06381 | 20 / 9 |
| R | 300 | CT014 | 6 | 0.04810 | 0.05084 | 0.05733 | -0.00649 | 0 / 0 |
| R | 300 | CT015 | 7 | 0.06559 | 0.06695 | 0.07101 | -0.00406 | 0 / 0 |
| Q | 130 | CT011 | 21 | 0.05816 | 0.10424 | 0.06603 | 0.03821 | 5 / 0 |
| Q | 130 | CT012 | 36 | 0.08413 | 0.19074 | 0.13118 | 0.05956 | 20 / 9 |
| Q | 300 | CT014 | 6 | 0.04810 | 0.05084 | 0.05856 | -0.00772 | 0 / 0 |
| Q | 300 | CT015 | 7 | 0.06559 | 0.06695 | 0.07241 | -0.00546 | 0 / 0 |

| Clock | Held Vc | Median | Time | Travel | Gain | Train time (s) | Train travel (m) |
|---|---:|---:|---:|---:|---:|---:|---:|
| R | 130 | 0.07115 | 0.14749 | 0.09363 | 0.05386 | 30–480 | 115–1840 |
| R | 300 | 0.05684 | 0.05890 | 0.06417 | -0.00528 | 30–1080 | 65–2340 |
| Q | 130 | 0.07115 | 0.14749 | 0.09861 | 0.04889 | 0–450 | 0–1725 |
| Q | 300 | 0.05684 | 0.05890 | 0.06548 | -0.00659 | 0–1050 | 0–2275 |

Under R, nominal travel reduces out-of-range observations at 130 m/min from 25 to 10 out of 57. All 13 high-speed visits lie within either training range. This support difference is a rival explanation for the apparent benefit at low speed. The calculation cannot isolate a contact or temperature mechanism.

## Decision and next action

**Inconclusive · retain both baselines.** Both low-speed parents favor travel and both high-speed parents favor time, independently of the clock convention. No difference is near the numerical tie threshold. Neither directional rule holds. A combined average would conceal the reversal.

For the physical comparison, preserve a training median, elapsed exposure and nominal cutting distance as separately reported controls. Use cumulative distance over past production and probe segments at their own recorded speeds. The single-setting product used here would be wrong for a changing history. Keep each test insert and both speed means visible. If a paired improvement fails against a simple baseline, report that explicitly. Never pick the comparator using the test errors.

Only two target parents per speed, one shared middle parent, unequal histories and uncertain labelling phase. The different time and distance coordinates change extrapolation. No raw vibration, mean VB, probe benefit or population interval was assessed.
