# When can a small change between probes overturn a decision?

## Scope and provenance

**Synthetic design check.** A is the production-speed probe and B is the common-speed probe. Let a and b be their fixed predictions and x and y the corresponding true flank widths. A positive gain favours B. The [registered plan](plan.json) asks how the paired score depends on treating the two observations as a shared state. All values here are illustrative micrometres (1 µm = 0.001 mm).

## Method and quality checks

Preflight returned `03be16a1875802bcbdcd34f728367392933e191a`. Run `python scripts/paired_gain.py` using Python 3.12.10. It took 0.27 s on CPU. The [source](../../../../scripts/paired_gain.py) evaluates

$$
G=|a-x|-|b-y|, \qquad 95\le x,y\le105, \qquad |x-y|\le d.
$$

Splitting the feasible square at x = a and y = b gives regions of affine gain. Its minimum and maximum occur at vertices, including intersections with the change limits. Here all vertices have integer coordinates. Exhaustive integer enumeration can therefore check both continuous extrema. The zero-change case collapses to one line. The box at d = 10 allows every pair of widths in the interval. The calculation assumes no direction of change.

Check all 41 × 41 prediction pairs from 80 to 120 µm at three change allowances. The nominal screen is a gain of at least 5 µm at x = y = 100. Among those passes, robust means a minimum of at least 5, reversible means a negative minimum, and the rest have a minimum from 0 to less than 5. No physical or statistical replicates are implied.

## Results

Of 1,681 ordered pairs, 512 passed at the midpoint. The counts below partition those 512. [Generated grid summary](gain-grid.json)

| Allowed change d (µm) | Robust | Below margin, no reversal | Reversible |
|---:|---:|---:|---:|
| 0 | 242 | 122 | 148 |
| 3 | 180 | 184 | 148 |
| 10 | 72 | 170 | 270 |

| Fixed predictions (a, b) | Midpoint gain | d = 0 | d = 3 | d = 10 |
|---|---:|---:|---:|---:|
| 112, 106 | 6 | [6, 6] | [3, 9] | [−4, 16] |
| 112, 94 | 6 | [−4, 16] | [−4, 16] | [−4, 16] |
| 118, 100 | 18 | [8, 18] | [8, 21] | [8, 23] |
| 100, 100 | 0 | [0, 0] | [−3, 3] | [−5, 5] |

For the first example the predictions exceed every possible shared width. A common offset cancels exactly. A 3 µm separation can reduce the gain to 3 µm, below the example margin. The second example has the same nominal gain, yet a different shared reading alone can reverse the ranking.

## Decision and next action

**Positive · advance the calculation to pilot planning.** Allowing 3 µm change cost 62 of the 242 robust shared-state decisions. Even the widest envelope retained 72. Both registered conditions hold. These are counts on a chosen grid. They do not estimate a failure probability or an actual speed benefit.

For the proposed study, first establish a plausible interval and change bound from independent optical checks. Evaluate both extrema on each fixed held-out pair. Average each bound over the same eligible visits, then equally by insert within speed and finally equally by speed. This gives a conservative envelope when errors are coupled across visits. It does not quantify sampling variation, refitting uncertainty or a calibration bias outside the set. Keep the primary measured MAE and report the sensitivity separately.
