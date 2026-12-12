# The post-cut diameter reconstructs every listed spindle speed

## Scope and provenance

**687 of 687 workbook rows agree with one geometric convention.** The [ExtraDrey v1.0 workbook](https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/e57d3e95-a8f7-4794-a306-94ca4af93fcf/content) has SHA-256 `6c44272f394817e4ded071127828b020cb9dbff54a6628c3801c1f60ae9feebb`. The earlier [rotation screen](../2026-12-12-01-rotation/REPORT.md) used 147 positive VBmax rows at one setting. The discrepancy suggested testing where the cutting speed was defined. Retain that discovery panel and the remaining 540 rows separately. This is one finite workbook, including unlabeled rows, with 24 distinct parent IDs.

## Method and quality checks

The approved design passed preflight at `84e8627550549061cf7d85fae6c2da72ec2dea2c`. Ran `python knowledge/reviews/extradrey_diameter.py data/public/extradrey-v1/workbook.xlsx` in 0.45 s with CPython 3.12.10. The script checked all IDs for uniqueness, the pinned digest, positive numeric fields, feasible denominators and the partition sizes. No parameters were estimated.

For material diameter I and radial depth S (mm), compare three candidate reference diameters I, I − S and I − 2S. For a concentric external cut these represent the starting surface, mid-depth and the nominal finished surface. For each diameter D, predict n = 1000 T / (π D) in rev/min using column T in m/min. Compare with column V at an absolute arithmetic tolerance of 0.000001 rev/min. This tolerance checks numbers stored in a file. No physical instrument tolerance is implied.

## Results

| Rows | Count | Parent IDs | I matches | I − S matches | I − 2S matches |
|---|---:|---:|---:|---:|---:|
| Earlier panel | 147 | 9 | 0 | 0 | 147 |
| Remainder | 540 | 17 | 0 | 0 | 540 |
| All rows | 687 | 24 | 0 | 0 | 687 |
| ap 1.1 mm | 8 | 2 | 0 | 0 | 8 |
| ap 1.2 mm | 251 | 11 | 0 | 0 | 251 |
| ap 1.6 mm | 428 | 21 | 0 | 0 | 428 |

The two partitions and the three depth strata describe the same rows. Parents recur across groups. The worst absolute discrepancy using I − 2S was 1.137 × 10⁻¹³ rev/min. Even the smallest discrepancy using I − S was 2.2701 rev/min, and using I it was 4.5038 rev/min. There were no post-cut exceptions. [All diagnostics](diameter.json)

## Decision and next action

**Positive · advance as a documentation control.** The listed RPM is arithmetically redundant given the nominal cutting speed, material diameter and radial depth. Using RPM as a feature may still change a restricted model's predictions because the transformation is nonlinear. It supplies no independent check of spindle tracking or settling. The arithmetic alone cannot determine which column was computed first, the controller mode, actual motion, cutting-edge position or a wear mechanism.

For our pilot keep incoming and outgoing diameters, radial depth, speed-definition convention, commanded settings and the independently observed rotational record separate. Check rotational spread across visits as well as diameter within a pair. This result does not change the preceding mixed three-edge verdict.
