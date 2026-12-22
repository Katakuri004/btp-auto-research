# Does knowing which cuts belong together improve a one-trace estimate?

## Scope and provenance

**Synthetic turning study · 22 December 2026 · q-0010.** During training the model sees a production-speed response A and a reference-speed response B on the same insert. At prediction time it gets A and the pre-pair exposure history. We ask whether the identity of the training partner improves the estimate of pre-pair mean flank width VB. The [primary proposal](../../../../docs/research-proposal.pdf) asks a different question about the value of taking B at evaluation.

The [H3 derivation](../../../../knowledge/reviews/paired-mechanics.md) and [claims C139, C141–143, C150–151](../../../../knowledge/CLAIMS.md) motivate a speed interaction and a test on unseen speeds. All numerical inputs are illustrative. No physical damping, measured insert histories or public-data forecasts enter this test.

- Branch `codex/q-0010-paired`, base `555594e`, [code](contrast.py) pinned at `e3d2deb`, [plan](plan.json) at `6050ee5` and [independent design approval](design-review.json) with preflight at `c26656d`.
- CPython 3.12.10 and NumPy 2.5.2, one CPU process, 1.532 s including 3,465,343 CSV bytes. PCG64 seeds 221001–221192. No deviations. From repository root run

```sh
py -3.12 experiments/paired-training-transfer/runs/2026-12-22-01-contrast/contrast.py experiments/paired-training-transfer/runs/2026-12-22-01-contrast
```

## Method and quality checks

Each campaign has three inserts per production speed (120, 180 and 270 m/min). At eight visits per insert B uses 180 m/min. Each adjacent two-visit block has one AB and one BA order. All earlier cuts count toward travel. One fold holds out all three inserts at 120 m/min and the other all three at 270 m/min. The folds share tools. Each test set contains 24 A observations, including 12 taken first. No exclusions.

For the primary simulation define $x=180/V_c-1$ and $w=(VB-0.15)/0.10$ for VB in mm. The ideal response in N·s/m is $36+12x+1.5z+8w+8xw$, with $z=-0.5$ for first and $+0.5$ for second. The wear sensitivity scales with inverse speed. The same change in wear therefore produces a smaller signal at 270 m/min. An insert offset and a visit disturbance are shared. Each trace has its own noise. Each pair shares a pre-pair optical reading with up to 1 µm of simulated error.

The paired, unpaired and shifted fits use the same 96 training rows, basis and ridge penalty. In the response loss the matched fit subtracts $2\rho r_A r_B$ from $r_A^2+r_B^2$, with $\rho=0.8$. This is covariance weighting. We verified the equivalent sum and difference coordinates to within $10^{-9}$ on coefficients. Unpaired sets $\rho=0$. The shifted control averages MAE after rotating the three B partners by one and two inserts within production speed and scheduled stage. All 48 partners change in each rotation. Each B keeps its own label and position. Some simulated partners then share the same cut position, so shifting also disrupts order. The unpaired control avoids that ambiguity.

All response fits update a common exposure estimate using only A at prediction time. History and A noise scales come from inner whole-insert omissions. Altering every held label and B response by 1,000 in opposite directions left every prediction unchanged. Width predictions are bounded to [0, 0.35] mm. Full tables contain [6,912 insert records](insert.csv), [2,304 fit summaries](fits.csv) and [288 comparisons](grid.csv). Insert IDs restart with each seed. Errors and gains in the tables are in mm. A win means lower paired MAE in one campaign.

## Results

**Pairing improved estimation of the imposed interaction.** In the 120 m/min holdout the mean absolute error of the $xw$ coefficient fell from 2.095 to 1.534 N·s/m (26.8%). At 270 it fell from 2.219 to 1.619 (27.1%). This compares fitted coefficients with the known value of 8. A new A reading still contains a shared offset that the training contrast could cancel.

![A more accurate interaction coefficient did not yield a useful one-trace prediction gain](gain.svg)

**The wear gains were small.** Each gain is comparator MAE minus paired MAE. Average visits within insert and inserts within speed. Brackets give the campaign mean ±3 Monte Carlo standard errors across 192 independent draws, pointwise. They measure simulation precision, with no claim about physical inserts.

| Held Vc (m/min) | Paired MAE (µm) | Gain over unpaired (µm) | Gain over shifted (µm) | A first only, gain over unpaired (µm) |
|---:|---:|---:|---:|---:|
| 120 | 15.825 | 0.879 [0.309, 1.450] | 0.226 [0.036, 0.415] | 0.879 |
| 270 | 26.896 | −0.116 [−0.431, 0.200] | 0.054 [−0.206, 0.314] | −0.187 |

The three held insert positions averaged gains of 0.985, 0.927 and 0.727 µm over unpaired at 120 and −0.034, −0.249 and −0.063 µm at 270. A training-only estimate of $\rho$ averaged 0.797 and 0.790. Its MAE differed from the fixed paired model by less than 0.05 µm in each fold.

**What a weaker comparator would suggest.** Pairing gained 4.490 and 2.347 µm over exposure alone and 2.404 and 0.353 µm over training only on A. These comparisons change available signals or training volume. With zero interaction but a common wear slope, pairing still gained 0.687 µm over unpaired at 120. This small gain cannot establish an interaction. No campaign reached the 5 µm criterion against both controls at both speeds in any case, including the two null controls.

**Sensitivity.** With independent A and B disturbances the low-speed gain over unpaired became −0.675 µm. A curved response or a +4 N·s/m shift of held A changed the low-speed gain over exposure to −0.950 or −1.760 µm. The stress cases reuse the same inserts and do not independently replicate the primary test.

## Decision and next action

**Negative · drop a useful pairing advantage for this model.** All four primary upper bounds fell below the illustrative 2 µm rejection boundary. The positive criterion required lower bounds of at least 5 µm. The 2 µm scale comes from perturbing a shared test label by 1 µm at fixed predictions. Training-label uncertainty can additionally affect the fit.

Retain the physical A versus B comparison for supervisor review. Before reconsidering H3, measure single-trace variability, order sensitivity and remount offsets at both speeds on separate approved pilot edges. Compare any future fit with equal-row unpaired and covariance-weighted controls. A-first results still use earlier paired histories, so they cannot establish how an A-only operating policy would perform.
