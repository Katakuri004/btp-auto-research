# Can ten readings reveal a narrow band of flank wear?

**Spreading the readings reduced the worst missed width by 0.0200–0.0384 mm across the four main synthetic profiles.** Moving only the second pass left a gap at one end and gained nothing on worst miss. The count was ten in all three layouts. All could miss the thinnest bump entirely. Separate repeat measurements are still needed to estimate reading uncertainty.

[Plan](plan.json) · [Design approval](design-review.json) · [Calculator](../../../../scripts/wear_grid.py) · [Exact bounds](bounds.csv) · [Cases](cases.csv) · [Flat controls](flat.csv)

![How moving both passes changes the left boundary miss](sampling.svg)

## Scope and provenance

C27 distinguishes mean and maximum flank wear. C44–45 describe three parallel profiles on turning inserts. [Workpiece flatness](https://re.public.polimi.it/retrieve/f5195311-daf7-4b06-bd6d-dca95f6553a9/sampling%20strategy%20design_08.pdf) and [column-wise gear-tool measurements](https://publica-rest.fraunhofer.de/server/api/core/bitstreams/7ab62881-8933-419a-b57e-8c870d955773/content) are measurement analogies. Our [hypothesis](../../hypothesis.json) concerns where to read one unchanged flank image. No images, independent inserts, measured tolerances, fitting or exclusions entered this test.

## Method and quality checks

Use 0 to 1000 as the lateral coordinate of a fixed zone. A value of 100 is 10% of the zone length. For a peak at c, raise a 0.100 mm baseline by 0.060 mm times max(0, 1 − (|x−c|/h)ᵖ). Use p=1 for a triangle and p=2 for a parabolic cap. Clip at both zone ends. Test each integer c, four half-widths h and nine pairs of pass shifts from −10, 0, +10. Every individual reading may be off by up to 0.002 mm.

| Layout | First five positions | Second five positions | Peak estimate |
|---|---|---|---|
| Repeat | 100, 300, 500, 700, 900 | Same | Largest station average |
| Stagger | 50, 250, 450, 650, 850 | 150, 350, 550, 750, 950 | Largest reading |
| Shift second only | 100, 300, 500, 700, 900 | 180, 380, 580, 780, 980 | Largest reading |

All ten readings enter the mean. Compare it with the continuous integral divided by zone length. Integrate each side of the peak to the nearer of its support limit and the zone end. Boundary peaks have half the integrated excess of a central peak. The largest peak miss occurs when all readings are low by the full allowance. The extreme mean errors also occur at common error endpoints.

**Geometric check.** For sorted points in a zone, take the larger end gap or half the largest internal gap, whichever is greater. Call this distance r. The unshifted radii are 100, 50 and 100. The first and last gaps matter as much as the interior. The predicted worst loss is

`0.002 + 0.060 × min(1, (r/h)ᵖ) mm`.

It matched all 24 unshifted cases and both endpoint checks. Repeat and stagger were symmetric. Ten readings remained within the zone. The noiseless flat case returns its true width.

For these layouts the same expression with **r + 10** predicts the worst miss under the tested shifts. A nearest nominal point moves by at most 10. For repeat, that bound applies to both readings at the nearest station and hence to their average. The bound is attained by a peak at the left edge when both passes move right by 10. This also bounds intermediate rigid shifts **for peak loss** in these shape families. The mean-error test below is a finite enumeration only.

## Results

Each row shows the largest missed width for each layout in mm. Gain compares the two worst cases. It need not hold at every peak location. Signed mean error is measured minus true zone mean, in mm.

| Shape | h as % of zone | Repeat | Stagger | Shift second only | Gain | Stagger mean error |
|---|---:|---:|---:|---:|---:|---:|
| Triangle | 10 | 0.06200 | 0.03800 | 0.06200 | 0.02400 | −0.00320 to +0.00368 |
| Parabolic | 10 | 0.06200 | 0.02360 | 0.06200 | 0.03840 | −0.00424 to +0.00408 |
| Triangle | 15 | 0.04600 | 0.02600 | 0.04600 | 0.02000 | −0.00308 to +0.00342 |
| Parabolic | 15 | 0.03427 | 0.01160 | 0.03427 | 0.02267 | −0.00333 to +0.00299 |

- The four primary gains exceeded the 0.010 mm minimum. The largest absolute stagger mean error was 0.00424 mm, below the 0.005 mm design limit.
- **Narrow limit.** At h=4% every layout could miss the whole rise, losing 0.062 mm with reading error. Both stagger shapes also exceeded the mean budget in at least one direction. At h=35%, gains fell to about 0.00857 and 0.00416 mm. Neither stress width meets all primary criteria.
- **False peaks.** On a flat surface the largest excess over truth was 0.002 mm for every layout. The largest excess over the observed mean rose from 0.0032 to 0.0036 mm, below the 0.004 mm cap. These caps follow from the noise envelope. They do not test realistic noise. For independent equiprobable errors of ±0.002 mm, the maximum reached the positive endpoint in 781 of 1024 repeat configurations and 1023 of 1024 for each distinct-point layout. Expected excess over truth increased from 0.001523 to 0.001996 mm. These counts concern the toy error law alone.

[All signed errors and boundary witnesses](cases.csv) use exact rational µm, including the **first** centre attaining each maximum. Divide by 1000 to convert to mm. The 216 rows each cover 1001 centres. The [control table](flat.csv) omits shifts because flat readings do not depend on location.

## Decision and next action

**Positive · advance a retired-edge comparison only.** Keep the primary mean VB grid and its blinded repeats. For an optional pilot diagnostic, use independently registered dense traces of retired edges, including ambiguous boundaries and narrow peaks. Subsample the same traces before testing on fresh blind readings. Compare the three layouts with one pass of ten evenly spaced points, record actual reading time, retain no-cut reimaging and show peak error alongside mean error. Equal registration makes the symmetric union identical to ten midpoints. The result supports coverage, with no special benefit established for two passes.

A single triangular or rounded rise, a simple baseline, bounded reading errors and rigid shifts cannot represent all deposits, chips, distortions or occlusions. Width and repeatability on local inserts remain UNKNOWN. Neither physical accuracy nor priority is established.

### Reproduction

Preflight returned `a4ef830d7440de9d2f410d5e8f104fef4ba2b723`. Under CPython 3.12.10 the frozen standard-library script ran in 0.559 s on CPU including startup. From the project root use a fresh output directory.

```sh
python scripts/wear_grid.py --out ../grid-replay
```
