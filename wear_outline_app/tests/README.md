# Tests of the wear outline page

These tests were written apart from the engine. They compare the page with the wear border that the dataset authors marked.

## Sample photographs: the rule

All samples come from inserts CT002, CT011 and CT012. The network never saw them in training or calibration. `make_samples.py` picks them by this rule and not by hand:

| Sample | Rule |
|---|---|
| typical-ct012, typical-ct011 | The 150x photograph with the middle border error of its insert |
| typical-ct002 | The 100x photograph with the middle border error of its insert |
| early-wear | First 150x photograph of edge CT002_2 after cutting began |
| late-wear | Last 100x photograph of insert CT012 |
| metal-at-edge | 150x photograph with the longest stretch of stuck metal in the authors' mask |
| hard-case | The largest border error of all 103 worn photographs |
| unworn | The 150x photograph of CT012 before cutting |
| not-a-tool | A drawing made by the script. It shows no tool |

The errors for this choice come from the Python code, before the page engine was tested.

`human` in `samples.json` is the lower border of the wear in the authors' mask, in jpg pixels. It is left out where the mask shows stuck metal or no wear. `humanGaps` lists the points before which the line must be broken.

## Scale

The scale comes from the burned-in 100 µm bar (`scale_bar.py`). Both picture sizes, 2048 x 1536 and 2880 x 2160, have the same bar: about 99 px at 150x and 67 px at 100x. **Insert CT011 is different.** Its bar is 10 to 11 % shorter in all 32 photographs: 89 px and 59 px. The tests use 0.8904 and 0.5855 pixels per µm for CT011. The project code uses 0.99055 and 0.66124 for every insert.

It is not certain which value is right for CT011. The largest wear in the published workbook agrees better with the project value. `reference.json` therefore has the CT011 results for both.

## Files

| File | Use |
|---|---|
| `reference.py`, `reference.json` | Results of the original Python code on 112 photographs |
| `engine_child.js`, `run_engine.py` | Run the page's own `engine/worker.js` in Node |
| `score.py`, `engine-photos.json` | Engine results against the authors' masks and against Python |
| `make_odd.py`, `score_odd.py`, `engine-odd.json` | Pictures without a tool, other tool pictures, changed photographs, size limits |
| `run_marked.py`, `engine-marked.json` | Edges marked by hand, unknown or wrong scale |
| `overlay.py` | Contact sheets to look at |

Photographs: ExtraDrey, S. Schibsdat, TU Hamburg, 2026, doi:10.15480/882.17237, public domain.

## How the numbers are made

- Border error: distance between the network's border and the authors' border, column by column. Only columns that the network calls seen and where the authors marked wear are scored. First the mean per photograph, then per insert, then the mean of the three inserts.
- Width error: the same columns, network minus authors. Both widths start at the drawn cutting edge, so an error of the drawn edge is **not** in this number. It is reported on its own.
- For changed photographs: mean distance from the authors' border points to the engine's border line. This is a little smaller than the border error above.

## Which engine version was tested

`engine-photos.json`, `engine-odd.json` and `samples/accuracy.json` belong to `engine/worker.js` with SHA-1 `3f9d75c6...`. Run the scripts again after any change to the engine.

Older version, before the engine could refuse (SHA-1 `cc5d986d...`): `engine-marked.json` (stopped early, two of five photographs complete), one 8000 x 6000 picture, and the changed versions bright, dark, hazy, slightly blurred, cropped, noisy, tilted, mirrored, JPEG quality 30 and phone perspective.
