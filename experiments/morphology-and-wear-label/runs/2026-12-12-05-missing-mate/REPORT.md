# A confident image match can survive removal of the correct view

## Scope and provenance

**Four incorrect selections in 42 deliberately incomplete triplets.** This is a falsification test on the same two parent IDs as the [known-present trial](../2026-12-12-04-pairing/REPORT.md). These are public [TUHH ExtraDrey v1.0](https://doi.org/10.15480/882.17237) turning images from the nominal C45 cell at Vc 230 m/min, f 0.25 mm/rev, ap 1.6 mm. Only the new ±60 s links and decisions on incomplete sets were untested. The earlier neighbour counts were already known.

## Method and quality checks

The [plan](plan.json) passed preflight at `bc5f923324c5a314a8ed61b88988e65f3f34d324`. Ran `python knowledge/reviews/extradrey_missing_mate.py data/public/extradrey-v1` with CPython 3.12.10, NumPy 2.5.5 and opencv-python-headless 5.1.0.95. The two cached TARs passed the pinned SHA-256 checks. Runtime was 152.34 s including hashing with one OpenCV CPU thread and OpenCL off. Peak RAM was unmeasured. The original scripts and thresholds were unchanged.

For each 100× target retain the neighbouring 150× views at −30 and +30 s. Substitute the −60 or +60 s view for the true time wherever available. A supported, unique winner needs at least twice the runner-up's inlier count. Geometry alone needs exactly one supported link. Each selector can abstain. The known-present control matched all 69 saved inlier counts and support flags in [pairing.json](../2026-12-12-04-pairing/pairing.json). Texture chose the true filename time for all 23 controls and geometry abstained throughout. All 111 requested links were scored. Reordering the diagnostics for 65 triplets gave invariant decisions for both selectors in all 390 orderings.

## Results

| Parent | Replacement (s) | Absent triplets | Texture errors | Texture abstentions | Geometry errors |
|---|---:|---:|---:|---:|---:|
| CT018_1 | −60 | 6 | 0 | 6 | 0 |
| CT018_1 | +60 | 6 | 0 | 6 | 0 |
| CT019_1 | −60 | 15 | 2 | 13 | 1 |
| CT019_1 | +60 | 15 | 2 | 13 | 0 |
| Total | Both | 42 | 4 | 38 | 1 |

All false selections point to the **−30 s neighbour**. Three distinct CT019 targets were affected out of sixteen, with none out of seven for CT018. Counts below are unique source inliers from the [saved link diagnostics](missing.json).

| CT019 target (s) | Replacement (s) | −30 s | +30 s | Replacement | Geometry decision |
|---|---:|---:|---:|---:|---|
| 210 | +60 | 232 | 58 | 17 | Abstain |
| 510 | −60 | 145 | 23 | 40 | Abstain |
| 510 | +60 | 145 | 23 | 17 | Abstain |
| 570 | −60 | 16 | 6 | 6 | Select −30 s |

## Decision and next action

**Negative · drop automatic acceptance on incomplete sets.** Any false selection defeats the frozen safeguard. Even the 232 to 58 comparison picked the wrong file. Known-present ranking remains a candidate diagnostic on independently indexed, complete sets. Require a visit manifest at acquisition, quarantine missing or ambiguous views and retain their visit rows in the coverage denominator. Do not substitute a neighbouring time.

The same two edge histories and overlapping views drive these counts. The two substitutions at 510 s share a target. The experiment cannot give a field error probability or validate physical time alignment, the workbook labels, or a wear datum. No threshold was refit.
