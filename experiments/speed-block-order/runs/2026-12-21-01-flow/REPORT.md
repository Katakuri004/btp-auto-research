# What does the order of two speed blocks reveal?

**The model permits an order effect. The public data do not identify its sign.** On real turning histories a hybrid reduced forecast error at 130 m/min and increased it at 300 m/min compared with additive wear. Keep the cheaper baseline and test a more informative measurement before spending stock on reversed production histories.

![Error by model and speed on public maximum-width histories](transfer.svg)

## Scope and provenance

[q-0007](../../hypothesis.json) has a mathematical question and a separate data challenge. [Design](plan.json) at `362be6518f4bbf194803975e0fc1dfafb73ec3c0`, [approval](design-review.json), [code](flow.py) at `2d54792`, base `9c97114`. The first question concerns two production histories ending at equal output. Swapping short observation cuts in the primary study tests a different effect.

- **Scale only.** [Abeni et al.](https://www.sciencedirect.com/science/article/pii/S2212827125001684) Tables 1 and 3 and Eq. 1 give linear-region slopes for an inclined flank station. Dividing 0.0036 and 0.0073 mm/min by 300 and 400 m/min respectively gives 0.012 and 0.01825 mm/km. We use Table 1 speed units despite the Table 3 header. Their Table 4 schedules do not match exposure at each speed across orders. Our shape parameters are constructed and do not reproduce their curves.
- **Measured public widths.** [ExtraDrey v1.0](https://doi.org/10.15480/882.17237) workbook, verified by [the reader](../../../../knowledge/reviews/extradrey_coverage.py). The previously examined C45 group has 70 maximum-width readings on four parent tools, one edge apiece. All have setup SE004, batch C2839, CNMG160608-MM5, f 0.25 mm/rev and ap 1.6 mm. Those histories have constant speed. They cannot establish a response to a switch. The project would use mean VB, a different target.

## Method and quality checks

Obtain the [workbook](https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/e57d3e95-a8f7-4794-a306-94ca4af93fcf/content) using the [setup instructions](../../../../SETUP.md#reproduce-the-proposal-calculations). Reproduce from the root with an existing output directory. Substitute a separate output folder to preserve the registered CSVs.

```powershell
py -3.12 experiments/speed-block-order/runs/2026-12-21-01-flow/flow.py data/public/extradrey-v1/workbook.xlsx experiments/speed-block-order/runs/2026-12-21-01-flow
```

CPython 3.12.10 and NumPy 2.5.2 on CPU. Execution including interpreter startup took 0.800 s. The four tables used 276,510 bytes before Git conversion. No GPU, private files, new installation or lab time. Memory unmeasured. The first post-run summary grouped unsorted rows and stopped before reporting the learned contrasts. Sorting by fold and length fixed the summary. No input, model, criterion or table changed.

### Mechanical test

Let x be nominal travel in km, W width in mm and W* = 0.15 mm. With r in mm/km and shape g dimensionless, the rate is

```text
dW/dx = r [1 + g (W/W* − 1)] = a + b W
a = r (1 − g)                  b = r g / W*
φ(b,x) = expm1(bx) / b         φ(0,x) = x
F(W,x) = W + (a + b W) φ(b,x)
```

Composing the two maps and subtracting gives an exact order contrast

```text
Δ = F_H(F_L(W,x),y) − F_L(F_H(W,y),x)
  = (a_L b_H − a_H b_L) φ(b_L,x) φ(b_H,y)
  = r_L r_H (g_H − g_L) φ(b_L,x) φ(b_H,y) / W* .
```

Starting width cancels. The two starting widths check the valid range only. Different speeds with a common g commute, even with strong state dependence. For short blocks the leading term scales with xy. The calculation keeps travel and time at each speed, f, ap and nominal removed volume identical. At mean diameter and the illustration's f = 0.1 mm/rev and ap = 1 mm, volume is 100(x+y) cm³. No heat, coating or load history enters this law.

### Learning from measured histories

We train a monotone state transition by transforming width to the integral of the reciprocal shape factor and fitting a nonnegative travel slope through the first reading. The seven shape candidates compete by training mean square error in mm². We allow either one common shape or a separate shape for each speed. The additive fit fixes g at zero. A Gaussian kernel ridge regression learns width increments alone or corrects residuals of the separate-shape flow. Its kernel vanishes at the anchor. All models see the first width of the held insert and then only travel and speed. No later test width updates a prediction.

Four crossed folds train on one parent per speed and test the two others. Each parent is scored twice, with equal weight after averaging partners. The same 66 later measurements recur. Time differences from the first point agree under either workbook clock. Check [fits](fits.csv), [held forecasts summarized by insert](held.csv) and [modelled reversals](reversals.csv). Forecasts beyond the training travel are preserved.

## Results

### How large can the calculated contrast be?

[The grid](screen.csv) contains 1,764 pairs. All endpoints remained within 0.30 mm. Every proportional, additive, zero-block and identical-law control was within 10⁻¹² mm of zero. The primary grid has 98 pairs per equal block length, including both starting widths. Counts exceed the stated terminal difference band with the frozen guard.

| km per speed | >2 µm | >5 µm | >10 µm | >20 µm |
|---:|---:|---:|---:|---:|
| 0.5 | 0 | 0 | 0 | 0 |
| 1 | 4 | 0 | 0 | 0 |
| 1.5 | 40 | 4 | 0 | 0 |
| 2 | 60 | 26 | 0 | 0 |
| 2.5 | 84 | 48 | 16 | 0 |
| **Total out of 490** | **188** | **78** | **16** | **0** |

Of the 78 above 5 µm, 40 were positive and 38 negative. Thirteen ordered shape pairs qualified at adjacent lengths. With gL = −0.5 and gH = 1, the predicted gaps were +5.247, +9.531 and +15.223 µm at 1.5, 2 and 2.5 km per speed respectively. This extreme example illustrates the rule. Grid counts give no frequency or probability in machining.

### Does a more flexible model predict a different tool better?

MAE in µm on later **maximum** width readings. CT011 and CT012 were at 130 m/min, CT014 and CT015 at 300 m/min. The last two columns weight the two parents equally. The same speed is available in training.

| Model | CT011 | CT012 | CT014 | CT015 | 130 | 300 |
|---|---:|---:|---:|---:|---:|---:|
| First width held constant | 56.69 | 68.36 | 58.81 | 81.63 | 62.53 | 70.22 |
| Additive | 20.46 | 29.54 | 18.68 | 19.81 | 25.00 | 19.24 |
| Shared shape | 21.25 | 29.61 | 18.32 | 20.39 | 25.43 | 19.36 |
| Separate shapes | 22.05 | 31.08 | 19.42 | 20.39 | 26.56 | 19.91 |
| Kernel | 10.29 | 19.52 | 22.20 | 28.09 | 14.91 | 25.14 |
| Flow plus kernel | 13.82 | 24.87 | 20.13 | 24.89 | 19.34 | 22.51 |

Each learned approach beat holding the first width by over 5 µm on every parent. The kernel alone produced 38 downward steps across repeated scores and failed the trend check. No other approach had a decrease and none left (0, 0.35] mm. These are model diagnostics. Optical widths can fluctuate. CT012 had 15 of 35 forecast points beyond training travel and CT015 had 1 of 6. The hybrid's signed last errors were −11.18, +58.66, +48.45 and −68.44 µm in column order. The last error can be much larger than mean error.

### Can we infer order from these data?

For each training pair, keep all shapes within 5 µm of that speed's best training RMSE. Start at the larger of the two minimum measured widths. Require both model endpoints within the training ranges' intersection. Fold digits identify the low and high training tools respectively (0 = first at its speed). Each entry is the **supported count / near-fit count** and signed gap range in µm.

| Training fold | 10 m each | 50 m each | 100 m each |
|---|---|---|---|
| 0-0 | 30/30, −0.008 to +0.007 | 30/30, −0.192 to +0.166 | 30/30, −0.767 to +0.671 |
| 0-1 | 20/20, −0.002 to +0.010 | 20/20, −0.060 to +0.243 | 20/20, −0.242 to +0.989 |
| 1-0 | 30/30, −0.006 to +0.004 | 29/30, −0.110 to +0.103 | 0/30, unsupported |
| 1-1 | 20/20, −0.002 to +0.006 | 20/20, −0.046 to +0.151 | 0/20, unsupported |

Only 249 of 300 near-fit scenarios had joint support and 35 supported cases had identical shapes. Every nonempty range admits both signs. The largest supported magnitude was below 1 µm. These ranges describe model choice on a finite grid. They are not sampling intervals or measured reversals.

## Decision and next action

**Advance the analytical diagnostic only. Defer reversed production trials.** The primary existence rule passed. The physical shortlist failed both tests. A separate shape did not beat simpler models at every parent and the sign was unresolved. The public data differ in speed, geometry and endpoint from the illustrative grid. A short, paired diagnostic cut cannot be assigned the long-block effect.

The next useful experiment is to separate the effect of speed on the **measurement** from its effect on **accumulated damage**. Keep one production speed per main insert. Preserve same-speed repeats and timing controls. Test a paired training model against additive progression, vibration and identical single-probe inputs. Use independent, reversed histories only if a separately calibrated model and metrology justify them. No evidence here establishes improved mean VB estimation on unseen production speeds.
