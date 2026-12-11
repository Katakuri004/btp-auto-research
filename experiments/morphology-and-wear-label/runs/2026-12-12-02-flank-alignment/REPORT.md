# A consistent image scale did not give a reliable flank outline

## Scope and provenance

**0 of 11 pairs passed.** This tests one automated outline method on one cutting edge from [TUHH ExtraDrey v1.0](https://doi.org/10.15480/882.17237), bitstream [CT017_1.tar](https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/d2e51c6f-97d9-43ff-bd5c-29cfc33ab4a4). The selected turning cell is nominal C45, Vc 230 m/min, f 0.25 mm/rev, ap 1.6 mm. The [previous audit](../2026-12-12-01-optical-coverage/REPORT.md) fixes the eleven filename times. None was assigned a workbook wear value. The 0 s images were used for development only.

## Method and quality checks

Preflight returned `29744a3ddff8976853cba811d99c018d046b0b99`. The [plan](plan.json) pins the [script](../../../../knowledge/reviews/ct017_flank_alignment.py). Run `python knowledge/reviews/ct017_flank_alignment.py data/public/extradrey-v1/CT017_1.tar.part` in Python 3.12.10 with NumPy 2.5.5 and opencv-python-headless 5.1.0.95. Execution took 24.69 s, CPU only. The SHA-256, TAR tail, unique paths and dimensions passed. No protocol changes.

The 0 s prints both read 100 µm. Check the text and bar spans separately, crop the annotation area, then fit an orientation-preserving similarity from interior matches (RANSAC seed 17). At 13 fixed columns on the 150× frame, compare projected first brightness crossings with the 100× outline. The centered 2/3 resize uses the same valid stations as the fit within each threshold. The two thresholds may retain different stations. Count every visit, including those with sparse coverage.

## Results

All printed spans were 101 px at 150× and 68 px at 100×. Texture scales ranged from 0.65847 to 0.66728, inside the endpoint sensitivity range 0.64078–0.70707. Absolute rotations stayed below 0.35°. These quantities check relative rendering geometry. They do not establish traceability.

Each error column shows **fitted / centered** 90th percentile absolute vertical discrepancy in **100× pixels**. The count is out of 13. Each threshold needs at least 11 common stations and fitted error ≤8 px. [Full observations and signed residuals](alignment.json)

| Time (s) | Inliers | Scale | Count at 55 | Error at 55 | Count at 90 | Error at 90 |
|---:|---:|---:|---:|---:|---:|---:|
| 60 | 675 | 0.6603 | 10 | 52.37 / 26.13 | 12 | 18.13 / 28.40 |
| 90 | 535 | 0.6673 | 10 | 7.14 / 35.05 | 7 | 3.55 / 44.27 |
| 120 | 582 | 0.6632 | 10 | 13.20 / 95.57 | 10 | 6.47 / 55.22 |
| 150 | 692 | 0.6633 | 11 | 28.16 / 49.00 | 11 | 8.61 / 54.50 |
| 180 | 622 | 0.6605 | 10 | 7.62 / 28.23 | 4 | 4.40 / 24.62 |
| 210 | 713 | 0.6601 | 7 | 9.20 / 20.73 | 12 | 5.71 / 23.90 |
| 240 | 803 | 0.6596 | 6 | 23.39 / 20.42 | 9 | 9.53 / 31.07 |
| 270 | 726 | 0.6590 | 11 | 13.66 / 30.33 | 9 | 8.93 / 19.83 |
| 300 | 830 | 0.6598 | 10 | 11.99 / 37.23 | 11 | 3.80 / 35.33 |
| 330 | 600 | 0.6585 | 12 | 52.31 / 30.63 | 10 | 4.32 / 35.68 |
| 360 | 645 | 0.6603 | 10 | 21.98 / 36.47 | 11 | 4.28 / 33.50 |
| **Median** | | | **10** | **13.66 / 30.63** | **10** | **5.71 / 33.50** |

Only 150 s had adequate coverage twice. It missed both error limits. Only 90 and 180 s had both errors within limits, with insufficient coverage. The descriptive medians include under-covered pairs. A low discrepancy on a small surviving subset cannot establish reliable measurement.

## Decision and next action

**Negative · retest.** Zero is inside the frozen rejection region of five or fewer usable pairs. Reject the fixed two-threshold outline method for this panel. Keep the interior texture fit as a candidate for transferring the original-edge reference across time. Compare two routes to that reference and include a known displacement. Lighting, relief, deposits and chipping remain possible explanations. The observed discrepancy is neither a normal wear width nor a reader repeatability estimate. No physical calibration or inference about other inserts follows.
