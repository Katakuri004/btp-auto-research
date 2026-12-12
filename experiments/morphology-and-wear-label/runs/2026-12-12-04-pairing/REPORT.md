# Picking the matching flank view when the true image is present

## Scope and provenance

**7/7 CT018 and 16/16 CT019 targets correctly paired by filename time.** Two reserved parent IDs from the matched nominal C45 cell (Vc 230 m/min, f 0.25 mm/rev, ap 1.6 mm). The [CT017 discovery](../2026-12-12-03-datum-transfer/REPORT.md) supplied the idea. No CT017 pixels entered scoring. The [frozen plan](plan.json) specifies download commands, official identifiers and MD5 values. [ExtraDrey release](https://doi.org/10.15480/882.17237)

| Archive | Verified bytes | Local SHA-256 |
|---|---:|---|
| [CT018_1.tar](https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/93a82171-7821-4110-931c-1e6a458ae6a4) | 965416960 | `3b4d34bde0c06e8553273122871b3ed99b752d977788c1d4c5915fba7f39fb14` |
| [CT019_1.tar](https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/3b98e8e5-26eb-423f-916e-5ec4cdb989c1) | 1243432960 | `c01a17665e588d3c8c761ad9d036ed42c52d65ffd38e11beb423e8118d399094` |

## Method and quality checks

The design passed preflight at `8552f76708ce7f8d0dd582eb7f9a3557ea57e6ff`. Both public downloads returned HTTP 200, taking 425.31 and 450.74 s concurrently. After acquisition, `python knowledge/reviews/extradrey_pairing.py data/public/extradrey-v1` took 110.09 s using Python 3.12.10, NumPy 2.5.5 and opencv-python-headless 5.1.0.95. No changes to the three pinned scripts.

For each interior 100× image compare the 150× views taken at the same filename time and 30 s either side. The winner needs geometric support and at least twice the next-highest number of inliers, with no ties. Geometry alone chooses only a uniquely supported link. The selectors receive match diagnostics with no time codes.

The 50 required frames were available without duplicate cropped payloads within edge. A separate template check located the 100 µm text at row 1451 in every frame, below the exclusive crop limit of row 1344. Full-image correlations exceeded 0.9997 and crop maxima were below 0.269. Scanning for horizontal blue runs of 40 pixels or more found one in-crop candidate at CT018 270 s, FF row 1124. Visual inspection showed a coloured surface patch, with the actual printed bar below the crop. The check targets the documented scale overlay. Other optical acquisition cues may persist. Reordering saved match diagnostics across all six permutations preserved both decisions in all 138 checks.

## Results

Counts are unique rounded 150× source inliers. The ratio divides the winner by the larger neighbouring count. Each triplet had two or three supported links, so geometry alone abstained 23 times. There were zero unavailable targets and no incorrect or rejected texture selections. [Link evidence](pairing.json)

| Edge | Target (s) | −30 s | Same | +30 s | Ratio | Supported |
|---|---:|---:|---:|---:|---:|---:|
| CT018_1 | 60 | 156 | 447 | 117 | 2.865 | 3 |
| CT018_1 | 90 | 112 | 679 | 111 | 6.063 | 3 |
| CT018_1 | 120 | 114 | 520 | 131 | 3.969 | 3 |
| CT018_1 | 150 | 123 | 512 | 106 | 4.163 | 3 |
| CT018_1 | 180 | 113 | 578 | 128 | 4.516 | 3 |
| CT018_1 | 210 | 105 | 548 | 103 | 5.219 | 3 |
| CT018_1 | 240 | 142 | 545 | 116 | 3.838 | 3 |
| CT019_1 | 120 | 304 | 798 | 332 | 2.404 | 3 |
| CT019_1 | 150 | 301 | 854 | 182 | 2.837 | 3 |
| CT019_1 | 180 | 189 | 737 | 297 | 2.481 | 2 |
| CT019_1 | 210 | 232 | 967 | 58 | 4.168 | 3 |
| CT019_1 | 240 | 61 | 757 | 43 | 12.41 | 3 |
| CT019_1 | 270 | 86 | 740 | 106 | 6.981 | 3 |
| CT019_1 | 300 | 81 | 716 | 137 | 5.226 | 3 |
| CT019_1 | 330 | 120 | 742 | 94 | 6.183 | 3 |
| CT019_1 | 360 | 112 | 724 | 130 | 5.569 | 3 |
| CT019_1 | 390 | 121 | 612 | 106 | 5.058 | 3 |
| CT019_1 | 420 | 80 | 814 | 155 | 5.252 | 3 |
| CT019_1 | 450 | 133 | 818 | 163 | 5.018 | 3 |
| CT019_1 | 480 | 116 | 675 | 102 | 5.819 | 3 |
| CT019_1 | 510 | 145 | 570 | 23 | 3.931 | 3 |
| CT019_1 | 540 | 15 | 587 | 21 | 27.952 | 3 |
| CT019_1 | 570 | 16 | 484 | 6 | 30.25 | 2 |

## Decision and next action

**Positive · advance as a file check.** Both parents exceeded their 6/7 and 13/16 requirements. The smallest winning ratio was 2.404. Overlapping triplets from two edges support a narrow finding about a known-present match. They cannot establish a general error rate. Shared lighting and local surface texture could both help pairing.

Test the case where the mate is missing. Keep the recorded file-to-visit key primary. The filename time identifies neither the correct workbook row for a label nor the physical wear boundary.
