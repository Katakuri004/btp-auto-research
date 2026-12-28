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

## Photographs and network, added in Version 7

```
python photos.py
python photos.py --plot
```

- network.json holds the values extracted from the project run `experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits`. photos.py checks every value quoted in the chapters.
- natural.json is written by natural.py from the supplied ExtraDrey masks. It lists each photograph with marked adhesion, the next visit, and the change of the visible edge and the wear border on marked and clear stretches. natural.py needs a project clone with data/public/extradrey-flank, built with hidden_boundary/fetch.py and build.py. The part that uses an earlier photograph also needs the saved predictions of that run, which are kept locally.
- These checks are exploratory. They were made after the network test on inserts already examined, from outlines supplied with the data. Eighteen of the 22 pairs share one edge.
