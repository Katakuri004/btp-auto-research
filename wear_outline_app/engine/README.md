# Engine

`engine.js` defines `window.WearEngine`. `worker.js` does the work in a web worker. Nothing leaves the browser.
It repeats `hidden_boundary/strip.py`, `data.to_input` and `train.two_pass` in JavaScript, with the network `main-f1-s0.pt`.

**Files.** `model/wear.onnx` 19.1 MB (large layers in 8 bits, small layers in 16 bits), `vendor/` 14.9 MB (onnxruntime-web 1.31.1, MIT licence). About 34 MB in all.

**Rebuild the model.** Install `onnx` and `onnxruntime` next to the project's torch, then run `python wear_outline_app/engine/export.py`.
It also writes `model/manifest.json`, which the progress bar uses. Run it again if a file in `vendor/` changes.

## Agreement with the Python code

128 photographs of 17 inserts, run in Node. "Python repeat" is the Python code against itself with another random seed.

| Difference | JavaScript to Python | Python repeat |
|---|---|---|
| Edge, median | 0.29 µm | 0.43 µm |
| Border, median | 0.88 µm | 1.45 µm |
| Photographs with border under 2 µm | 85 % | 77 % |
| Mean width, median | 0.73 µm | 1.12 µm |
| Photographs with mean width under 1.5 µm | 70 % | 62 % |

Large differences come from unworn inserts (0 s), and from edges so broken that the curve fit has several answers.
Without those (73 photographs), 78 % agree within 1.5 µm on the mean width, the same as the Python repeat.

## Good, doubtful, refused

The numbers are in `LIMITS` in `worker.js`. They were set on ExtraDrey inserts other than CT002, CT011 and CT012, against 95 unrelated pictures.

| Measurement | Refused | Doubtful | Code |
|---|---|---|---|
| Edge score: share of outline points on the curve × share of the edge with more texture on the tool side × length | under 0.2 | under 0.5 | `edge_not_found`, `edge_weak` |
| Texture on the tool side, away from the edge | under 1 | | `edge_not_found` |
| Share of the edge where the border is seen | under 50 % | under 70 % | `border_mostly_unseen` |
| Spread of the network's border, in strip rows | over 75 | over 20 | `unlike_training` |

The same photographs gave these answers, so they are not an independent test:
worn 51 good, 14 doubtful, 2 refused; unworn 8 good, 29 doubtful; unrelated 86 refused, 9 doubtful.
A hand-marked edge skips the first two rules.

## Limits

- The network never saw an unworn insert. It draws a land of about 50 µm there. Most of these are marked doubtful, but not all.
- Photographs of other tools are not reliably refused. Of 28 tried, 6 came back good.
- With an unknown scale the engine assumes that the picture is 2048 pixels wide at 150x. A crop breaks that assumption.
- One photograph takes about 4 to 6 seconds on the laptop used here, on one thread.
