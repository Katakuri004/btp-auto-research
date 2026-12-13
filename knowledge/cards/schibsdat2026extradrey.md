# schibsdat2026extradrey

- **Full reference:** Sebastian Schibsdat (2026), *Tool Wear Experiment Dataset for the Evaluation of Sensor Informativeness in Longitudinal Turning (ExtraDrey)*, TUHH Universitätsbibliothek. [DataCite record](https://commons.datacite.org/doi.org/10.15480/882.17237) · [Repository](https://doi.org/10.15480/882.17237)
- **Access:** FULLTEXT for the release documentation. Read the DataCite and TU Hamburg dataset description, original bundle inventory, README, label definition and Experiment Documentation workbook. Raw sensor files remain uninspected.
- **Process and type:** CNC longitudinal turning, dataset.

## Setup and data

- The description states that the experiments use C45+N and X5CrNi18-10, keep cutting parameters fixed over each edge's life, and vary conditions between tests using a fractional factorial design.
- The record lists force, tool acceleration, acoustic emission and temperature sampled during cuts, periodic optical measurements and per-experiment VBmax labels (C12). It states a 30 s cutting interval and links documented settings. The registration lists a Public Domain Mark 1.0.
- The workbook exposes Tool ID, Cutting edge, material, cutting speed, feed, depth, cumulative cutting time start and end, sensor availability and VB_Max. It has 66 distinct pairs of Tool ID and Cutting edge, while the README and original bundle list 67 separate edge archives (C15). The archives total about 181 GiB based on repository file sizes.
- Of the workbook records with a tool and edge ID, 627 contain VB_Max. The raw usability of those labels and per-edge sensor alignment are UNKNOWN. Reconcile the workbook keys with archive names, check the meaning of Tool ID and verify label validity before analysis. Group by the parent tool if it identifies a shared physical insert.
- The release README specifies one uncompressed TAR per edge and sensor files under `Experiment_Data/` named `ES0XX_YYY_Data.mat` (C36). It describes a 30 s synchronized export in MATLAB v7.3 with VB_Max in the metadata. Keep the label and any post-inspection fields out of sensor features. The acceleration field names, physical units and raw checkpoint alignment are UNKNOWN until checked. [Official README](https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/adf1b408-a9ed-4136-994c-d9b97bdcbcab/content)

## Assessment

Promising primary source for the computational fallback. The [companion paper](schibsdat2026sensorvergleich.md) already compares five sensor types. A follow-up can test transfer using verified independent groups and a time baseline. Start with a stratified subset of archives and substantiate any independent replication. The [DataCite relation record](https://api.datacite.org/dois/10.15480/882.17237) identifies an older version, so the two versions do not constitute independent datasets.

The verified CT017_1 TAR has no regular members in its Experiment_Data directory (C37). The predecessor workbook documents ES001 experiments, while the proposed matched subset uses ES003. The sensor comparison needs a verified source with the same experiment keys. The current CT017 optical inventory has paired 100× and 150× image paths and corresponding heightmaps at eleven distinct end-time keys (C39). Use them for a single-edge coverage and calibration study with a separately verified time and reference geometry. [Sensor-path audit](../../experiments/extradrey-exposure-baseline/runs/2026-12-12-01-ct017-raw/REPORT.md) · [Optical-path audit](../../experiments/morphology-and-wear-label/runs/2026-12-12-01-optical-coverage/REPORT.md)

## Image tests on the same release

The CT017 [outline check](../../experiments/morphology-and-wear-label/runs/2026-12-12-02-flank-alignment/REPORT.md) and [two-route reference transfer](../../experiments/morphology-and-wear-label/runs/2026-12-12-03-datum-transfer/REPORT.md) failed on all eleven selected endpoints (C42–C43). Neither established a measurement datum. On the reserved CT018 and CT019 panels, [image ranking](../../experiments/morphology-and-wear-label/runs/2026-12-12-04-pairing/REPORT.md) selected all 23 matching filename times with the correct frame present (C47). When it was [deliberately withheld](../../experiments/morphology-and-wear-label/runs/2026-12-12-05-missing-mate/REPORT.md), the same selector accepted an earlier frame on four trials at three CT019 times (C49). The 42 challenges share targets and views. Use a separate acquisition index to confirm identity and completeness. No result here determines workbook timing or validates physical mean VB.

The [full matched inventory](../../experiments/extradrey-exposure-baseline/runs/2026-12-12-02-matched-inventory/REPORT.md) now covers all three selected archives. CT018 and CT019 also have empty Experiment_Data directories (C52). No exact or alternate-case MATLAB basename in this subset matched the 38 keys. The remaining release and nested payloads were outside this lookup. Reopen sensor modelling only against a verified same-key source.

## Cutting speed and RPM

The [three-edge comparison](../../experiments/reference-speed-rpm/runs/2026-12-12-01-rotation/REPORT.md) finds unequal within-edge RPM spans at a nominal Vc of 230 m/min (C53). CT019 extends far outside the rotational range of the other two parents. Its prediction errors inflate when RPM enters a simple time model (C54). In [all 687 rows](../../experiments/reference-speed-rpm/runs/2026-12-12-02-diameter/REPORT.md), V agrees with the geometric RPM from the nominal finished diameter I − 2 S, using T as nominal cutting speed (C55). Do not treat these column values as independent proof of steady motion. The arithmetic gives no direction of derivation or measured dynamics.

The [speed-holdout stress test](../../experiments/time-or-distance/runs/2026-12-12-01-held-speed/REPORT.md) uses 95 labelled rows from the single SE004/C2839 combination at 130, 230 and 300 m/min. CT013 supplies two edges but only one parent at the middle speed. The simple time and nominal travel lines reversed rank between extreme speeds, with the training median better on all four withheld parents (C59–C60). This concerns a finite maximum-width example with uneven ranges. It leaves the three-parent-per-speed transfer gate unmet.

## Matched-output check · 13 December follow-up

[Four C45 histories](../../experiments/equal-output-growth/runs/2026-12-13-01-matched-stock/REPORT.md) reuse two parent IDs each at 130 and 300 m/min. Levels separate by the 120 cm³ landmark but the change to 300 cm³ reverses direction in one of four cross-pairs (C91–92). Both clocks and the diameter correction retain the mixed point signs. The 70 rows supply repeated observations. Effective insert independence, timing and peak location remain unresolved. These labels cannot establish a pre-pair mean-width effect.
