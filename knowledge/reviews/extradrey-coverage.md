# ExtraDrey turning cohort coverage

**11 December 2026 · Metadata and label audit**

The workbook supports a **provisional single-speed, tool-held-out baseline**. Across all matching material, feed and depth settings, zero pairs and zero triples of cutting speeds had three labeled parent Tool IDs per speed after excluding reused parent IDs. Only one speed cell in the workbook reached three parent IDs before that exclusion.

## Source and checks

- Schibsdat’s ExtraDrey v1.0 turning release, DOI 10.15480/882.17237. The audit reads only the 109,333-byte **Experiment Documentation** workbook. The repository description gives `VB_Max` in µm, converted here to mm. Its material description uses C45+N, while the cells for the candidate say C45. Verify that correspondence before attributing a specific material condition to the selected series. [Repository description](https://tore.tuhh.de/entities/product/83322c14-70fe-4d09-b491-2506bd6689a3) · [Source workbook](https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/e57d3e95-a8f7-4794-a306-94ca4af93fcf/content)
- The sheet has 687 distinct experiment IDs, 627 numeric positive `VB_Max` cells and 60 records without a cell at AG. Among the labeled rows, 626 report both acceleration and tool images present. One reports acceleration present and images absent. These are workbook flags. Label accuracy and raw alignment remain UNKNOWN.
- The headers identify cumulative cutting time in seconds (Q/R), depth \(a_p\) in mm (S) and cutting speed \(V_c\) in m/min (T). The values in feed U agree for all 687 rows with feed distance Y divided by \(V \times X/60\) revolutions, using spindle rpm V and measurement duration X in seconds. The feed values therefore represent mm/rev despite the abbreviated worksheet header. Q/R span 30 s on 649 rows, so use explicit timing fields.

## Speed-transfer screen

Group labeled rows by exact workbook material, \(f\) and \(a_p\), then compare speeds within each group. Count distinct parent Tool IDs (M) separately from edges (N). Remove any parent ID shared between the speeds in each candidate comparison. Eligible pairs and triples require at least three remaining parents per speed and a pooled wear-range intersection of positive width. The workbook yields 17 matched material/feed/depth settings and 34 labeled speed cells. The single cell with at least three parent IDs is C45 at \(V_c=230\) m/min, \(f=0.25\) mm/rev, \(a_p=1.6\) mm.

The closest nominal three-speed cohort is C45 at \(f=0.25\) mm/rev and \(a_p=1.6\) mm. Its three tool-ID sets are disjoint. The pooled intersection is **0.12359–0.15266 mm**. The last column counts observed labels inside the unrounded intersection.

| \(V_c\) (m/min) | Labeled rows | Parent IDs | Edges | Pooled \(VB_{\max}\) range (mm) | Rows inside pooled intersection |
|---:|---:|---:|---:|---:|---:|
| 130 | 57 | 2 | 2 | 0.03380–0.15266 | 21 |
| 230 | 147 | 9 | 10 | 0.04733–0.33077 | 29 |
| 300 | 13 | 2 | 2 | 0.12359–0.28194 | 3 |

The three high-speed observations in that band come from two parent IDs. Pooled ranges capture extrema and give limited information about sampling within the band. All three cells report the same nominal insert geometry. The 230 m/min cell mixes two setup IDs and three batches. Requiring the setup and batch shared by both extremes (SE004/C2839) reduces 230 m/min to **25 labels from one parent tool**. This leaves too little replication for the planned speed-transfer evaluation.

## Secondary fallback

Within the 230 m/min cell, take **SE005, batch C2839, geometry CNMG160608-MM5** as the most populated subgroup with at least three labeled parent IDs under one recorded setup and batch. It has **49 labels** across CT017, CT018 and CT019. Their per-tool wear envelopes overlap from **0.09442 to 0.19043 mm**. That band contains 11, 9 and 18 reported labels, respectively. A single-condition time and sensor baseline could hold out one complete parent tool per fold after checking which archives and physical tools those IDs represent, and verifying timestamp alignment and label provenance. All rows and edges from a parent tool belong to one fold. Three test tool groups give a limited feasibility result.

Use this retrospective common band to choose diagnostic samples for raw alignment. Use all eligible aligned visits for the primary single-setting benchmark and treat performance within a shared wear band as a scoped sensitivity analysis. Fix a test band from pilot or engineering limits before inspecting main results in the proposed physical study. [Reviewed archive catalogue](../../experiments/extradrey-exposure-baseline/runs/2026-12-11-02-archive-alignment/REPORT.md)

## Raw and optical follow-up on 12 December 2026

The CT017 archive matched the current release's size and MD5 and a complete TAR listing showed no regular MATLAB members (C37). The official predecessor (`10.15480/882.15882`) lists a 4,330,885,632-byte Experiment_Data.tar, but its checksum-verified 13,528-byte workbook documents fourteen ES001 experiment keys from CT002 and CT003. None of the 38 selected ES003 keys appears in that workbook. The sensor TAR contents of the predecessor and the raw completeness of the other current-release archives remain UNKNOWN. Evaluate any reissued sensor files against the exact parent, experiment and acquisition IDs. [CT017 result](../../experiments/extradrey-exposure-baseline/runs/2026-12-12-01-ct017-raw/REPORT.md) · [Predecessor data item](https://tore.tuhh.de/entities/product/2cbd3ac5-64f5-44c6-803a-b924db3308c5) · [Predecessor workbook](https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/fc171811-f48f-4582-b1ea-47dc8273e074/content)

CT017 provided paired 100× and 150× flank images and heightmaps for all eleven checked end-time names, with no matching masks (C39). Start times also matched image pairs and overlapped ten end-time keys. This supports assembling an optical calibration panel for one edge. Verify temporal association and measurement agreement separately. The proposed fixed-speed probe still needs a controlled lathe experiment. [Optical result](../../experiments/morphology-and-wear-label/runs/2026-12-12-01-optical-coverage/REPORT.md)

## Reproduce

Run from the project root with Python 3.12. The [audit script](extradrey_coverage.py) uses the standard library, limits the workbook read to 1 MB, checks its SHA-256 and prints the parent IDs, condition counts and wear ranges. An independent read-only OpenPyXL check reproduced the workbook totals, the exact fallback subgroup and per-tool endpoints. The source workbook bytes have SHA-256 `6c44272f394817e4ded071127828b020cb9dbff54a6628c3801c1f60ae9feebb`.

```powershell
py -3.12 knowledge/reviews/extradrey_coverage.py
```

## Matched inventory update · 12 December 2026

The [three-parent audit](../../experiments/extradrey-exposure-baseline/runs/2026-12-12-02-matched-inventory/REPORT.md) closed the direct MATLAB lookup. CT018 and CT019 add 27 selected keys and zero matches to the 11 CT017 misses. A second raw header scan confirmed the result. The three cached TARs contain images and compressed files. No assertion is made about other containers or the remaining parents. The [image challenge](../../experiments/morphology-and-wear-label/runs/2026-12-12-05-missing-mate/REPORT.md) separately disqualifies automatic recovery of missing views by the tested texture rule. Do not fit an acceleration model from the availability flags.
