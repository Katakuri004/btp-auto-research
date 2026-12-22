# How reliable is a prediction band on an entire new insert?

## Scope and provenance

**A speed change could invalidate a narrow band even with 39 separate calibration inserts.** A simulated ±5% change in wear per unit travel reduced coverage of all eight checkpoints from about 90% to about 70%. The change in rate was imposed. Its relationship to turning speed on a real machine is UNKNOWN.

The [proposed study](../../../../docs/study-gates.md) has six development inserts per speed holdout before fitting. The [registered test](plan.json) evaluates ordinary nonrandomized split conformal bands under more generous calibration budgets. C119–120 of the [claims ledger](../../../../knowledge/CLAIMS.md) supply the rank and exchangeability assumption. C22 and C60 motivate separate tool and speed checks. No experimental records entered this simulation.

## Method and quality checks

Each of 65,536 independent simulated campaigns generated 39 calibration inserts and one new insert. With eight equal-travel checkpoints, the frozen estimate at checkpoint $j$ was $40+25j$ µm. Each reference mean VB adds an offset uniform on ±15 µm shared by the insert and a fresh visit error uniform on ±6 µm. The shifted references add $dj/8$ µm to the same test insert. At $d=±10$ µm the nominal increase per checkpoint becomes 23.75 or 26.25 µm. Even the worst opposing errors and largest imposed shift leave an increase of at least 10.5 µm. All widths remain inside 0–300 µm by construction.

1. Use each calibration insert’s largest absolute error as its score. Take rank $k=\lceil0.9(n+1)\rceil$ of $n$ scores as a common radius. Use infinity when $k>n$. Count a hit only if every test width lies inside the band.
2. Under exchangeability, each rank of the new insert among $n+1$ distinct scores is equally likely. Exact enumeration recovered $k/(n+1)$ in all six cases. No finite matched threshold ties or exclusions occurred. All four finite matched estimates passed the frozen simulation check.
3. For each shift, subtract rescued paths from newly missed paths and divide by campaigns. The same trajectories occur across sizes and shifts. Simultaneous 99% Monte Carlo margins over 59 quantities are ±0.846 percentage points for coverage, ±1.692 for paired losses and ±0.000356 mm for mean full width, rounded outward. These bound simulation noise under the model. They give no assurance about physical errors or any particular calibration set.

Reproduce from the repository root with `py -3.12 experiments/insert-interval-coverage/runs/2026-12-22-01-bands/bands.py experiments/insert-interval-coverage/runs/2026-12-22-01-bands`. The [pinned code](bands.py) used CPython 3.12.10, standard library, seed 2026122209 and one CPU process. Runtime including startup was 13.134 s, CSV output 5,850 bytes. Memory and token usage UNKNOWN. No GPU, paid service, private data or apparatus.

## Results

![Simulation comparing pooled visits with complete new inserts and testing both signs of a rate change](bands.svg)

| Calibration inserts | Rank | Matched coverage | −5% rate | +5% rate | Mean full width (mm) |
|---:|---:|---:|---:|---:|---:|
| 6 | 7 | 100% | 100% | 100% | Unbounded |
| 8 | 9 | 100% | 100% | 100% | Unbounded |
| 9 | 9 | 89.96% | 70.08% | 70.05% | 0.036940 |
| 18 | 18 | 94.73% | 73.64% | 73.50% | 0.038662 |
| 19 | 18 | 89.91% | 70.09% | 69.98% | 0.036784 |
| 39 | 36 | 89.88% | 70.02% | 69.90% | 0.036693 |

At six and eight inserts every band was unbounded. All other bands were finite. Moving from 18 to 19 inserts keeps rank 18, changing the exact matched probability from 18/19 to 18/20. Even the more conservative 18-insert case dropped below 74% coverage in each direction of the 5% shift.

At nine inserts with a +10 µm terminal shift, 15,779 paths lost coverage and 2,734 gained it. This left 45,910 covered paths, down from 58,955. At the smaller ±5 µm shift, coverage was 82.87–83.01%. At ±20 µm it was 40.38–40.81%. [All 42 comparisons](coverage.csv)

**Why 48 visits cannot replace more inserts.** Pooling six sets of eight errors at zero shift gave a finite band with mean width 0.030644 mm. It covered 469,771 of 524,288 visits (89.60%) and 46,297 of 65,536 complete paths (70.64%). The [pooled diagnostic](pooled.csv) changes both the unit and the target. It cannot isolate the contribution of within-insert correlation alone.

## Decision and next action

**Positive for the simulated shift warning.** Across the six primary comparisons (9, 19 and 39 inserts, both signs), loss was 19.82–19.98 percentage points. The smallest simultaneous lower bound was 18.13, above the planned five-point threshold. These tests deliberately omit the speed effect and assume a common additive error structure. They establish no actual size or direction of a speed effect.

Retain individual held-insert errors and optical measurement bounds in the proposed nine-insert study. A finite 90% band under this method needs at least nine independent calibration inserts in addition to any fitting and testing. Before budgeting for them, specify acceptable width and a credible calibration population, then verify complete trajectories separately at each intended speed.
