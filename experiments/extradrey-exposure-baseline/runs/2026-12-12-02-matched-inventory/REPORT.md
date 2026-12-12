# Matched turning cohort has no direct MATLAB file matches

## Scope and provenance

**Zero of 27 additional keys and zero of 11 control keys.** The selected [ExtraDrey v1.0](https://doi.org/10.15480/882.17237) cell is C45, Vc 230 m/min, f 0.25 mm/rev, ap 1.6 mm, setup SE005, batch C2839. The [frozen catalogue](../2026-12-11-02-archive-alignment/archive-observations.json) supplies the three bitstream IDs, original lengths and 38 common-band workbook keys. These are the same TARs used for [CT017](../2026-12-12-01-ct017-raw/REPORT.md) and [CT018 and CT019](../../../morphology-and-wear-label/runs/2026-12-12-04-pairing/REPORT.md). The known CT017 outcome is a control.

## Method and quality checks

Preflight returned `44f5d64aa5a850856900215a76a3fd1cf519b263`. Ran `python knowledge/reviews/extradrey_mat_inventory.py data/public/extradrey-v1` under CPython 3.12.10 in 8.37 s on CPU. No new transfers or dependencies. Each archive passed its byte length, release MD5, saved SHA-256 and complete zero-tail checks. The 38 output IDs matched the frozen parent lists. All three TARs contain five directories each, one named `Experiment_Data`. No other nonregular types were present. The CT017 file counts match the earlier inventory.

For each key count regular members at `<edge>/Experiment_Data/<key>_Data.mat` and check case-insensitive basenames across that parent. Count every regular file by final extension including any duplicates. [Hashes and all key counts](inventory.json)

## Results

| Parent | Zero tail (bytes) | Regular | .jpg | .gz | .mat | Files under Experiment_Data | Exact | Basename |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CT017 (control) | 5,632 | 180 | 90 | 90 | 0 | 0 | 0/11 | 0/11 |
| CT018 | 3,584 | 192 | 96 | 96 | 0 | 0 | 0/9 | 0/9 |
| CT019 | 5,120 | 251 | 126 | 125 | 0 | 0 | 0/18 | 0/18 |

## Decision and next action

**Negative · drop this lookup.** Neither changing case nor searching elsewhere in the same archive recovers a documented basename. The result applies to regular members of the three identified archives. No member payloads were decoded. Other encodings, nested contents, other parents and other release locations remain untested.

Keep the workbook exposure comparison separate. Require an independently identified source at the same experiment keys, channel checks and verified alignment before fitting a sensor comparator. A missing file is unobserved evidence about sensor performance.
