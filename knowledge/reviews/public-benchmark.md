# Vicomtech turning split audit

**10 December 2026 · Exploratory public-data result**

The ranking of two simple vibration models changed when evaluation moved from mixed-tool rows to unseen tools. A training-set median beat both on unseen tools. This audit tests the evaluation procedure for the proposed project. Testing the diagnostic pass itself requires paired measurements on the lathe.

## Data and comparison

Vicomtech's pinned public turning release contains 2,054 one-second feature rows from 13 tool IDs. The analysis uses only the three RMS axes of accelerometer 1 and the released flank-wear label, `Vb`. Tool ID defines the split. The CSV is 3.35 MB and its SHA-256 is checked by the script. The dataset licence is CC BY-SA 4.0. [Pinned release and licence](https://github.com/Vicomtech/dataset-machine-tool-wear/tree/fa7941101847541cdd31339d6481ee61d152d80f)

**Hypothesis.** Training on other rows from the test tool will reduce mean absolute error (MAE) relative to holding the tool out. The two regimes use the same test rows and training-set size.

- For each tool and repeat, randomly sample about 20% of its rows for testing.
- Train the held-out model on all rows from other tools. For the mixed model replace an equal number of randomly selected other-tool rows with the remaining rows from the test tool. Both training sets exclude every test row.
- Compare a training-target median, ridge regression with penalty 1, and five-nearest-neighbour regression. Fit input standardization on each training set. The two sensor models use the same three RMS inputs.
- Average per-tool MAE across 10 seeded repeats, then give each of the 13 tool IDs equal weight. Repeated draws quantify sensitivity to test-row selection within each tool. They share trajectories.

## Results

| Model | Held-out-tool MAE | Mixed-tool MAE | Gap | Tool IDs with positive gap |
|---|---:|---:|---:|---:|
| Training median | 79.36 | 77.47 | +1.89 | 12/13 |
| Ridge | 85.59 | 80.38 | +5.21 | 12/13 |
| Five nearest neighbours | 104.73 | 59.72 | +45.01 | 12/13 |

MAEs and gaps are in native CSV `Vb` units. The gap is held-out minus mixed MAE. Five nearest neighbours was best in the mixed-tool comparison, and the training median was best in the held-out comparison. On tool 11 five-nearest-neighbour MAE was slightly lower under whole-tool holdout. The script prints all 13 tool-level comparisons.

Use whole-insert holdout and a simple baseline in the lathe experiment. The size of the observed gap applies to this release, feature set and comparison. Allowing same-tool rows changes the composition of the training set and the likely proximity of training and test observations on that tool. The audit cannot resolve the separate effects of those mechanisms.

## Limits and follow-up

- The source CSV has no explicit timestamp, pass or measurement flag. Temporal ordering and which labels came from optical measurements are UNKNOWN in this release. The parent paper's cutting procedure describes linear interpolation between measurements (§3.2 and Fig. 12). A source with checkpoint IDs, measured-label flags and elapsed cutting time is needed for a chronological or cutting-time baseline. [Parent study](https://doi.org/10.1007/s00170-023-10811-9)
- The README describes `Vb` as flank wear. Its physical export unit is UNKNOWN, so the script preserves native values. The paper used a reported wear cutoff for its RUL task. Establish the mapping from paper files to the public CSV before pooling claims or converting these MAEs.
- The release provides no identifiers for paired production and fixed-condition diagnostic passes. Treat the audit as evidence about evaluation design. Hold out production speed in the lab study and use a common set of physically paired checkpoints for model comparison.

## Reproduce

Run from the project root with Python 3.12 and NumPy. Verified with NumPy 2.5.2, seeds 3251 through 3260. The download is read in memory. A locally downloaded copy of the same public release can be supplied with `--csv`.

```powershell
py -3.12 knowledge/reviews/public_benchmark.py
```
