# Flank wear outline: prototype

A web page that draws the outline of the flank wear land on a photograph of a worn turning insert. Open a sample, or drop in your own microscope photograph. Everything runs in the browser, and photographs are never uploaded.

**Live:** https://katakuri004.github.io/btp-auto-research/

This is a prototype from a bachelor's project on flank wear readings in CNC turning (Group M2-G6, Department of Mechanical Engineering, Delhi Technological University). It shows the trained network of [hidden_boundary/](../hidden_boundary/RESULTS.md) at work. It is not a measuring instrument.

## How it finds the outline

1. **Cutting edge, by image processing.** The page looks for a sharp tool in front of a blurred or dark background and fits a smooth curve to its edge (as in `hidden_boundary/strip.py`).
2. **Strip.** The flank is straightened into a strip along the edge, at 2 µm per pixel.
3. **Wear border, by the network.** A U-Net with a ResNet-18 encoder (16.9 million parameters, checkpoint `main-f1-s0`) reads the lower border of the wear land in every column, and says whether it can see it there.
4. **Answer.** The page gives the mean and the largest width where the border was seen, and says "good", "doubtful" or "refused" by limits set on other inserts and on unrelated pictures.

## How accurate it is

Tested on 103 worn photographs of inserts CT002, CT011 and CT012, which the network never saw in training or calibration, against the borders marked by the dataset's authors. Each insert counts equally. Details are in [tests/README.md](tests/README.md).

| Measure | Error |
|---|---|
| Wear border, mean (median) | 12.4 µm (8.1 µm) |
| Mean width | 8.1 µm |
| Largest width | 19.6 µm |
| Cutting edge found | 103 of 103 |
| Unrelated pictures refused | 25 of 27, the other 2 doubtful |

## What it cannot do

- It learned only from ExtraDrey photographs of coated carbide turning inserts at 150x and 100x. Other tools, processes, cameras or lighting can mislead it. Photographs of whole inserts or other tools are usually refused, but 3 of 22 were accepted.
- It never saw an unworn edge and draws a false land of about 55 µm there.
- "Good" does not mean correct. A few photographs were 35 to 45 µm off with the border seen almost everywhere.
- The drawn cutting edge lies about 11 µm outside the tool. Metal stuck at the edge can make the land look wider.
- Widths need a scale. The 100 µm bar on the CT011 photographs is about 10% shorter than on the others, so marking the bar on the photograph is safer than the presets.

## Run it yourself

Any static web server works, for example `python -m http.server 8000` in this folder, then open http://localhost:8000. Opening `index.html` straight from the disk does not work, because the browser blocks the model file.

- One file that opens without internet: `python wear_outline_app/offline.py output/flank-wear-outline.html` (about 51 MB).
- Rebuild the model files and the agreement with the Python code: [engine/README.md](engine/README.md).
- Tests and sample choice: [tests/README.md](tests/README.md).

## Credits

- Photographs: ExtraDrey, S. Schibsdat, TU Hamburg, 2026, doi:10.15480/882.17237, public domain.
- onnxruntime-web 1.31.1, MIT licence, Microsoft.
