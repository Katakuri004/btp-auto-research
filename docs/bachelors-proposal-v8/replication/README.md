# Reproduce the numerical work

## Offline checks

From this folder use Python 3.11 or newer.

```
python report.py
python test_remount.py
python report.py --plot
```

Only the optional plot step needs Matplotlib. The report already includes vector plots. The numerical script aggregates support flags, identifies each change between platforms, checks the geometric examples from the stated widths, recomputes the component variance and reports binomial, Wilson and control precision examples. It does not refit images. The remount tests use synthetic rows only.

The chapter distinguishes the following evidence.

- inputs.json contains public numerical extracts from the [project archive](https://github.com/Katakuri004/btp-auto-research/tree/50491a1629ae5acc779dc3a378a24e069f17e356/v3). Under experiments/e04_registration/results, diagnosis.json supplies wear_decay_and_drift, cross_edge_wrong_pairs and the two bar summaries. baseline_reproduction.json supplies missing_mate_ct018_ct019.by_edge. The latter candidate-selection test remains an archival result.
- The geometry block comes from equal_area_experiment in experiments/e08_e09_e14_sim/results/e09_morphology_sensitivity.json. The analytic grid uses a 1,000 µm span. A displacement of the sampling grid and an equal opposite displacement of the patch give the same intersection counts.
- The 16 component inputs, three-mount 5 µm rectangular case, alternative expanded uncertainties and Monte Carlo result come from uncertainty/results/e03_gum_budget.json. See the source archive for the original simulations. The budget is a planning scenario, not a claim of achieved precision.
- recheck.json contains the second computation on the same public image files. It is independent of the recorded output but uses the original implementation. A calculation on new tools is still needed. This archive contains no laboratory images.

## Optional rerun from public photographs

Obtain the three tar files CT017_1, CT018_1 and CT019_1 from [ExtraDrey](https://doi.org/10.15480/882.17237) and place them under data/public/extradrey-v1 in a project clone with the above archive version. The repeat run used Windows, Python 3.12.10, OpenCV 5.1.0 and NumPy 2.5.5. Use paths to your own clone.

```
python recheck_images.py PATH_TO_CLONE new_run.json
python check_spans.py PATH_TO_CLONE
```

The scripts check archive hashes, import the pinned project routines and read the files locally. A new output filename is required. They do not upload data. The four routes cover 199 repeated comparisons of three edges. Two first-to-later decisions differed. On CT018_1 the local horizontal spans of 464 px at 90 s (FF) and 519 px at 180 s (FFL) were below 600 px. One of the six wrong-edge controls passed on unmasked images only in the repeat run. The mechanism of the platform difference is unresolved. The unmasked case is distinct from the four masked routes.

## Proposed laboratory record

Copy remount.csv into the private lab archive once per state per insert. Record the signed x and y check displacements and the three widths in µm for every mounting and station. Preserve missing entries. Link records by ID to the original traces and sample, calibration, exposure, clearance, damage and time records. Run `python remount.py before.csv after.csv` for one insert. The utility checks coordinates, ranges and differences. A failed or missing reading still counts in enrolment. Check treatment, control and safety conditions separately. Completed records must stay local.

## Photographs, network and pilot design, Version 8

```
python photos.py
python photos.py --plot
python design.py
```

- photos.py checks every photograph and network value quoted in the chapters. It needs only the three JSON files in this folder. With `--plot` it draws the two charts. With `--pair` it draws the practice pair from local photographs.
- readings.json is written by readings.py. It holds the effect of marked metal on the mean and largest width of each photograph, the test with metal patterns laid on clear photographs, the second outlines, the pairs in which metal goes, stays or appears, the averages over random clear stretches, and the comparison with the published wear values.
- natural.json is written by natural.py. It lists the natural pairs and includes the check that finds the visible edge from brightness alone. Its rule also asks for that brightness edge, so its mean width change is 17.3 µm where readings.json gives 17.0 µm. The chapters quote readings.json for the widths.
- Both scripts need a project clone with data/public/extradrey-flank, built with hidden_boundary/fetch.py and build.py. They take about half a minute.
- network.json holds the values taken from the project run `experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits`.
- design.json is written by design.py. It simulates what the proposed pilot could detect under the planning uncertainty.
- SEARCH.md lists the literature queries.
- The analysis of the photographs is exploratory. It was planned after the data had been seen, from outlines supplied with the data. Eighteen of the 22 pairs share one edge.
