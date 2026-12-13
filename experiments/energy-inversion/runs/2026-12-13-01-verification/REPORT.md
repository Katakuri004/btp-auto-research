# A forward energy model misses the wear target when inverted

## Scope and provenance

This is our analytic check of [Zhao et al. (2020)](../../../../knowledge/cards/zhao2020specific.md), C77–79. Their task was to estimate net specific energy **given** wear. We ask the reverse question. All published numbers were visible at design time. The separate setting is one verification group with unknown insert independence. Its reference is the mean of before and after readings. Our proposed pilot targets a fixed-zone width before a pair of passes.

## Method and quality checks

The [pinned calculation](../../../../knowledge/reviews/energy_inversion.py) uses Eq. (11) and Tables 2–4 on [p. 389](https://tnuaa.nuaa.edu.cn/njhkhten/article/pdf/202003005#page=5). In the authors' units define K = 0.0950 × ap^(−0.2894) × f^0.0424 × n^0.4543. With ap = 0.9 mm, f = 0.23 mm/rev, n = 720 rev/min and measured U = 2.4637 J/mm³, compute VB = (U/K)^(1/2.6144) − 1 in mm. Hold the settings fixed. The comparator ignores energy and predicts the median of the 16 calibration widths. The verification label enters neither prediction.

The forward value using printed coefficients and the reported reference is 2.58673 J/mm³. The authors tabulate 2.5860. The planned last-digit envelope of 2.58400–2.58946 contains that value. Forward/inverse round trips passed. We varied each four-decimal input by half its last digit, enumerated coefficient corners and bounded the absolute errors and their difference. This checks representation alone. It omits sensor error and uncertainty from fitting.

## Results

| Method | Estimate (mm) | Signed error (mm) | Absolute error with rounding (mm) |
|---|---:|---:|---:|
| Median of calibration widths | 0.15250 | +0.01050 | 0.01040 to 0.01060 |
| Inverse using measured energy | 0.12091 | −0.02109 | 0.02063 to 0.02155 |

The reference is 0.1420 mm. The inverse loses to the median by at least 0.01003 mm at the reported precision. Neither estimator meets the illustrative 0.010 mm limit. Under the exact printed model, decreasing or increasing VB by 0.010 mm around the reference changes predicted energy by −2.27% or +2.31%. Measured energy is 4.76% below the recalculated prediction. This is a residual on one setting. Its origin is unresolved. [Unrounded values](inversion.json) · [Execution record](result.json)

## Decision and next action

**Negative for unmodified inversion at this setting.** Even the smallest absolute error exceeds the limit and the most favorable gain is negative. Drop this shortcut. The forward study addressed a different objective. A machine-specific power signal may still provide information. Assess that separately only with approved access, calibrated channels, known timing, matched idle states and independent inserts. Compare against exposure and vibration on identical observations.
