# Can missing high-wear visits make a sensor look better?

**Yes, in this constructed test.** At low speed a copy of the vibration predictions appeared to cut mean absolute error by 6 µm. It missed the last two visits on each insert. Comparing the two forecasts on identical visits gave zero improvement. Those same missing records could also hide a useful late-wear signal.

![A copy appears better only because it skips the last two visits](availability.svg)

## Scope and provenance

[q-0006](../../hypothesis.json) checks how we score an optional sensor in the [turning study](../../../../docs/turning-campaign.md). [C16, C19, C20 and C103](../../../../knowledge/CLAIMS.md) motivate the controls. They do not show that our sensors miss late cuts. Six **synthetic** insert histories represent the two held speeds. Each has three inserts, eight increasing mean VB targets per insert and two observations A and B per target. The middle training cohort plays no part. There were zero measured inserts and no fits.

The [plan](plan.json) and [independent design review](design-review.json) were committed in `feb1d0d9aaf1bb528bff97d240efac8083828e55` after pinning [the program](availability.py) at `37fb994` on base `52f81a1`. Run from the repository root with an existing output directory. Use a separate output directory for reproduction to preserve the registered tables.

```powershell
py -3.12 experiments/sensor-common-visits/runs/2026-12-21-01-availability/availability.py experiments/sensor-common-visits/runs/2026-12-21-01-availability
```

CPython 3.12.10, standard library, single CPU. Elapsed time including Python launch was 0.587 s. Three CSVs used 455,847 bytes before Git conversion. Memory was unmeasured. No GPU, licensed software or private inputs. No change to the frozen design. Uniform masks were enumerated exactly, with no sampling or seed.

## Method and quality checks

The [visit table](visits.csv) contains 2,304 sets of prescribed widths and predictions in µm. An insert key is speed and insert index together. The eight profiles and three channel controls reuse the same six inserts. Score each probe separately within insert. Average the three insert scores equally within speed. Each full probe has 24 targets at that speed. Mask only the optional forecast O. Vibration V remains eligible throughout.

For an insert with at least one shared visit, write **a** for its fraction of visits retained, **S** for those visits, **M** for the missing ones and **V(S)** for vibration MAE there. Improvements below are reductions in MAE.

| Question | Arithmetic | Interpretation |
|---|---|---|
| Does the extra channel help where both work? | P = V(S) − O(S) | Matched comparison |
| How much does it help over a whole history? | F = a × P | Use V on every missing visit |
| What if we use unequal rows? | N = V(all) − O(S) | Mixes prediction quality with coverage |
| How large is the error from unequal rows? | D = N − P = (1 − a) × [V(M) − V(S)] | Valid with both sets nonempty. D is zero with full coverage. |

The identity follows by splitting V(all) into the weighted observed and missing means. In a real trial the selection term remains measurable when V and optics survive. The missing O errors do not. **Average the per-insert products** for fallback if coverage differs. If an insert loses every O, its fallback gain is zero and the matched three-insert mean stays blank.

[Scores](scores.csv) contain 1,152 speed summaries and individual gains in mm. Compare the first or last k visits lost with the expectation over equally likely omissions of k visits within each insert, for k = 1, 2, 3. Duplicate forecasts must give zero paired gain. A 6 µm constant improvement must keep its paired gain. The late-only control removes all error at visits 7 and 8 and leaves earlier errors unchanged. The complete-data comparison for that control is observable only in the simulation.

## Results

**Primary comparison.** With two lost visits, the expected selection effect from uniform omissions is zero. The table shows the excess under loss of visits 7 and 8 for the duplicate. A and B have identical contrasts because their errors differ by a fixed offset. Units are µm. Each triple is in insert order −1, 0, 1.

| Rising error setting | Low inserts | Low mean | High inserts | High mean | Both probes and speeds ≥5? |
|---|---|---:|---|---:|---|
| 2 | 1, 2, 3 | 2 | 2, 3, 4 | 3 | No |
| 4 | 3, 4, 5 | 4 | 4, 5, 6 | 5 | No |
| 6 | 5, 6, 7 | 6 | 6, 7, 8 | 7 | Yes |
| 8 | 7, 8, 9 | 8 | 8, 9, 10 | 9 | Yes |

All insert contrasts are positive. The adjacent settings 6 and 8 clear the example 5 µm margin at both speeds. Omitting any one scored insert gives 5.5–6.5 and 6.5–7.5 µm at setting 6 (low, high), then 7.5–8.5 and 8.5–9.5 at setting 8. No single insert determines the conclusion. These are sensitivity ranges with fixed predictions.

**Changing the losses.** For rise6, losing the last one, two or three visits gives 3, 6, 9 µm at low speed and 3.5, 7, 10.5 µm at high speed. Losing the earliest visits reverses the signs. At k = 2 the last-visit effect is zero for flat errors, −6 and −7 µm for falling errors, −2 and approximately −2.33 µm for a central peak, and +6 and +7 µm for a late step. The direction depends on the error profile.

**Uniform loss is not a guarantee.** There are 28 ways to omit two visits per insert. Among [21,952 mask triples](uniform.csv) at rise6, 24 at low and 125 at high speed produce a spurious gain of at least 5 µm. Those counts are exact under independent uniform masking. They cannot estimate the frequency of failure on a lathe. Each stage retains 75% in expectation under uniform loss. Last-two loss retains 18/18 early visits and 0/6 late ones, despite identical total coverage of 18/24.

**What can we learn from those 18 visits?** For rise6 at low speed, probe A, V has 33 µm error overall and 27 µm on the shared visits. Every gain in this table uses µm.

| Optional predictions missing visits 7 and 8 | Unequal rows N | Same visits P | Fallback F | Had all 24 been available |
|---|---:|---:|---:|---:|
| Exact copy | 6 | 0 | 0 | 0 |
| 6 µm better at every visit | 12 | 6 | 4.5 | 6 |
| Perfect only at the final two visits, copy elsewhere | 6 | 0 | 0 | 12.75 |

The first and last optional models are indistinguishable on the surviving visits. **Neither has an observable late-stage score.** Losing an entire insert or all inserts left the planned matched means blank in 192 rows. For the constant improvement, the corresponding fallback gains are 4 and 0 µm.

**Effect on the project question.** If A is complete and B's optional copy loses the last two visits, the low-speed comparison gives 33 − 25 = 8 µm on unequal rows. On common rows it is 27 − 25 = 2 µm. The full vibration result is 33 − 31 = 2 µm. At high speed the same calculation gives 9 µm on unequal rows and 2 µm on shared rows. This comparison requires the same visits across both probes as well as both channel sets.

## Decision and next action

The prespecified positive rule is met for the synthetic comparison. Advance the reporting rule only. Keep the full vibration comparison, measure performance on the intersection of eligible visits and report all-visit fallback separately. Record counts by insert, speed, probe, order and wear stage before recommending equipment. Predefine the minimum coverage and the moment when the fallback must be chosen. If missing signals cannot be detected in time, the fallback is hypothetical.

No causal effect, fitted channel quality, operating threshold or purchase recommendation follows. Rising errors, fixed offsets and selective losses were assigned. Noise, failure during training, missing optical targets and loss of the vibration reference need separate evidence. The team must verify timing and coverage on the actual apparatus.
