# One cutting speed, different rotational coordinates

## Scope and provenance

**Inconclusive across the three matched edges.** Only CT019 crosses the predeclared first-order span. The nominal setting does not put a common bound on how far the rotational coordinate moves in this panel.

The [ExtraDrey v1.0 workbook](https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/e57d3e95-a8f7-4794-a306-94ca4af93fcf/content) has SHA-256 `6c44272f394817e4ded071127828b020cb9dbff54a6628c3801c1f60ae9feebb`. Primary sample is C45, Vc 230 m/min, f 0.25 mm/rev, ap 1.6 mm, setup SE005 and batch C2839. The broader nominal cell includes these same three parents plus six others. The 49 and 147 positive VBmax labels were previously used for the [time baseline](../../../extradrey-exposure-baseline/runs/2026-12-11-01-time-only/REPORT.md).

## Method and quality checks

Preflight returned `3c39c26b0a48e20aeb7d9aaf230edbbc49553fab`. Ran `python knowledge/reviews/extradrey_rotation.py data/public/extradrey-v1/workbook.xlsx` in 0.63 s with CPython 3.12.10, standard library only. All 687 keys were unique and the 147 scored rows passed the feed check. The test used all eligible rows without clipping upper predictions or excluding extreme errors. The scored populations are 3 parents with 3 edges and 9 parents with 10 edges.

Compute the within-edge span of the listed 1× coordinate as (maximum RPM − minimum RPM)/60 in Hz. Express it in grid spacings by multiplying by the window duration in seconds. Four seconds comes from an [external hard-turning example](../../../../knowledge/cards/twardowski2019hardened.md). A grid spacing alone gives no guarantee of spectral separation. Column V is a documented number. No time trace was available to verify it.

Fit a training median and a nonnegative-slope time line by the earlier method. For comparison use affine least squares on RPM, time (R) and both together. Weight training parents equally and their rows equally within parent. Floor predictions at zero. Hold out all of each parent, including both CT013 edges together. Report MAE in mm on workbook maximum flank wear. Unconstrained and sign-constrained time slopes gave the same errors to the shown precision. Both macro baseline pairs reproduce C30. [Full output](rotation.json)

## Results

| Edge | Visits | RPM range | 1× span (Hz) | 4 s spacings | Material diameter (mm) | Max discrepancy |
|---|---:|---:|---:|---:|---:|---:|
| CT013_2 | 16 | 532.45–611.11 | 1.311 | 5.244 | 123.0–140.7 | 2.67% |
| CT013_3 | 9 | 566.21–611.11 | 0.748 | 2.993 | 123.0–132.5 | 2.67% |
| CT017_1 | 14 | 500.42–514.49 | 0.234 | 0.938 | 145.5–149.5 | 2.25% |
| CT018_1 | 15 | 504.21–515.57 | 0.189 | 0.757 | 145.2–148.4 | 2.25% |
| CT019_1 | 20 | 515.57–739.51 | 3.732 | 14.929 | 102.2–145.2 | 3.23% |
| CT021_1 | 18 | 643.33–678.51 | 0.586 | 2.345 | 111.1–117.0 | 2.97% |
| CT022_1 | 14 | 503.17–514.49 | 0.189 | 0.754 | 145.5–148.7 | 2.25% |
| CT031_1 | 7 | 605.55–657.78 | 0.871 | 3.482 | 114.5–124.1 | 2.88% |
| CT032_1 | 25 | 668.60–808.07 | 2.325 | 9.298 | 93.8–112.7 | 3.53% |
| CT033_1 | 9 | 728.47–752.43 | 0.399 | 1.597 | 100.5–103.7 | 3.29% |

The 1 s spacing count is numerically equal to the span in Hz. One of three matched edges crosses one spacing at both durations. For the broader nominal cell, seven of ten cross at 4 s and three of ten at 1 s. All 147 rows include a material diameter I. The last column is the maximum absolute fractional difference between π I V/1000 and T, expressed in percent. Check whether the release used another diameter convention before treating I as the local cutting diameter.

| Cohort | Held-out parent | Rows | Median | Time | RPM | Time + RPM |
|---|---|---:|---:|---:|---:|---:|
| matched | CT017 | 14 | 0.03641 | 0.01582 | 0.03542 | 0.02396 |
| matched | CT018 | 15 | 0.04085 | 0.03149 | 0.04544 | 0.02833 |
| matched | CT019 | 20 | 0.02722 | 0.03114 | 0.73524 | 0.16104 |
| matched | Macro | 49 | 0.03482 | 0.02615 | 0.27203 | 0.07111 |
| overall | CT013 | 25 | 0.04259 | 0.02577 | 0.04209 | 0.02580 |
| overall | CT017 | 14 | 0.03765 | 0.01834 | 0.02955 | 0.01681 |
| overall | CT018 | 15 | 0.03927 | 0.01279 | 0.04444 | 0.02008 |
| overall | CT019 | 20 | 0.02487 | 0.03577 | 0.02633 | 0.04132 |
| overall | CT021 | 18 | 0.04874 | 0.01829 | 0.04584 | 0.01964 |
| overall | CT022 | 14 | 0.04646 | 0.03141 | 0.04246 | 0.03201 |
| overall | CT031 | 7 | 0.03127 | 0.05246 | 0.03129 | 0.05161 |
| overall | CT032 | 25 | 0.07233 | 0.02028 | 0.06746 | 0.01843 |
| overall | CT033 | 9 | 0.03607 | 0.00920 | 0.06385 | 0.01489 |
| overall | Macro | 147 | 0.04214 | 0.02492 | 0.04370 | 0.02673 |

In the CT019 matched fold the training range ends at 515.57 rev/min. CT019 extends to 739.51 rev/min. The RPM-only error of 0.73524 mm is preserved. Adding RPM to time raises that fold's MAE from 0.03114 to 0.16104 mm while CT018 improves. In the broader cell time alone and the joint model give 0.02492 and 0.02673 mm macro MAE. These regressions are descriptive checks of extrapolation, with overlapping training sets and no sensor data. No cross-speed prediction was tested.

## Decision and next action

**Inconclusive · retest the diameter convention.** The frozen rule required all three matched spans on the same side of one 4 s spacing. CT017 and CT018 were below it and CT019 above. The other seven edges cannot change this verdict. The table is a census of listed entries, with no uncertainty interval for physical speed or future performance.

Freeze a check of which diameter reproduces the listed RPM using nominal Vc and depth of cut. This idea arose from the discrepancy column. An arithmetic identity would clarify which quantities are independent. In the pilot measure actual rotation and local geometry, preserve the training ranges, and flag extrapolation without deleting difficult visits. No conclusion follows here about a physical vibration peak or a reference-speed gain.
