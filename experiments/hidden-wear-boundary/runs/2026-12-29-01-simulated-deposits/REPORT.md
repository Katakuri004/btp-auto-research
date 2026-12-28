# Can a network place the wear boundary under a deposit better than a straight line?

## Scope and provenance

**Public turning photographs with simulated deposits · 29 December 2026.** Plain-language summary: [RESULTS.md](../../../../hidden_boundary/RESULTS.md). Every step, including failures: [STEPS.md](../../../../hidden_boundary/STEPS.md).

- Input: ExtraDrey v1.0 (DOI 10.15480/882.17237, public domain mark), CNC longitudinal turning, one insert geometry (C12, C38). 547 flank photographs of 17 inserts were straightened. The cached input has SHA-256 `1e0f56db…a88fc`. Per-file hashes stay in the local fetch index.
- Reference: the pixel masks supplied with the release (`LabelDefinition.txt`: 85 flank wear, 170 tool, 255 adhesion). They show the border visible in an uncleaned photograph, not a post-cleaning boundary. An earlier setup paper by the same group (p. 9) describes annotation in MATLAB Image Labeler. It counted adhesion as wear (C41).

> UNCERTAIN: whether that annotation method and policy apply to this release. It has a separate adhesion class, used in 72 of the 328 masks: 44 of CT012, 19 of CT011 and 9 of CT013. "Human label" below rests on the earlier paper.
- No matched turning photographs before and after deposit removal were found in the audited public data (C235). C72 reports a cleaning effect in **milling** and is context only.
- Code pinned at `ae7165c`, [plan](plan.json), [independent design approval](design-review.json) and preflight at `73ba9f5`. Command: `.venv/Scripts/python hidden_boundary/run.py --steps 2000 --out <this folder>`.

**Corrections to the plan's wording.** The plan says CT011 and CT012 were fetched after the design was fixed. They arrived while it was being finished, before the step count and the cannot-tell limit were set. They were excluded from training, calibration and every development score, so "withheld while the design was finished" is accurate. The plan also states the earlier paper's adhesion policy as if it covered these masks, and omits the separate adhesion class. Columns touching that class are excluded from labels and scores.

## Method and quality checks

Each photograph is straightened along a robust curve fitted to the tool outline (2 µm per pixel, 480 µm deep). A U-Net on an ImageNet ResNet-18 encoder with along-edge convolutions gives a distribution over 256 depths and a visibility score per column (16.9 M parameters). A first pass reads the boundary. A second pass receives the straight-line interpolation of the first pass and may correct it.

Simulated patches use real worn-land texture in procedural outlines drawn without the boundary. A case is redrawn until at least ten labelled points are hidden, so case selection depends on the boundary even though the outline does not. Scoring textures come from inserts outside training, including the test insert itself.

Seven inserts are each tested once. Two others choose the checkpoint, scale the 90% band and set the cannot-tell limit. Average points within a case, eight fixed cases within a photograph, photographs within an insert, then inserts equally.

| Check | Outcome |
|---|---|
| Insert in more than one of training, calibration and test | None, asserted in code and checked by the design reviewer |
| Photographs scored | 128 of 153 masked 150× photographs on the seven inserts. 20 excluded at time zero, 5 for edge fit or too few usable label columns |
| Label scale against published `VB_Max` | Mean absolute difference 10 µm on 20 CT013 photographs, 16 to 60 µm on five other inserts, where the deepest wear can lie outside the view |
| Human outlines at 150× against 100× | 5.5 to 15.9 µm by insert, six inserts. Includes alignment and magnification differences |
| Machine traces | 8 µm from human labels on CT013, 18 to 95 µm elsewhere. Used only in training, only from CT013 onwards |
| Worn edge excluded for the adhesion class | Mean share over scored photographs: CT012 17.6% (22 of 28 photographs affected), CT011 4.4% (8 of 15), CT013 3.7% (4 of 20), none elsewhere |
| Deviations from the frozen command | None. [extra.py](extra.py) was added afterwards for t intervals, gap widths, fair mean width, adhesion labels and latency |

**Known exposure.** CT004, CT005, CT006 and CT013 were scored in development runs before the plan was frozen.

## Results

**Primary: gain −0.27 µm, bootstrap 95% interval −0.82 to 0.22, t interval −1.02 to 0.47.** The positive rule needed a lower bound of at least 2 µm and the negative rule an upper bound of at most 0. The bootstrap over seven inserts is known to be too narrow. The t interval gives the same outcome.

| Insert | Photographs | Network error (µm) | Photo-only line (µm) | Gain (µm) | Line with true ends (µm) |
|---|---:|---:|---:|---:|---:|
| CT001 | 47 | 23.64 | 22.88 | −0.76 | 19.44 |
| CT002 | 9 | 18.40 | 16.71 | −1.69 | 15.26 |
| CT003 | 16 | 24.03 | 23.83 | −0.19 | 18.77 |
| CT004 | 12 | 18.83 | 19.67 | 0.84 | 14.27 |
| CT005 | 19 | 19.41 | 19.04 | −0.38 | 15.20 |
| CT006 | 5 | 25.86 | 26.05 | 0.19 | 13.84 |
| CT013 | 20 | 10.59 | 10.66 | 0.07 | 8.29 |
| **Mean** | 128 | **20.11** | **19.84** | **−0.27** | **15.01** |

![Network and photo-only line per insert](error-per-insert.png)

**Withheld inserts.** All seven fold models score them, averaged by insert. CT011 (15 photographs): network 16.42, line 17.09, gain 0.67 µm. CT012 (28): 11.79, 11.35, −0.44 µm. Two inserts cannot support an interval. The scores skip the columns marked as real adhesion, so they do not test real deposits.

**Secondary targets fixed in advance.**

| Target | Result | Met |
|---|---|---|
| Hidden error at most 15 µm | 20.11 [16.41, 23.38] | No |
| 90% band coverage 85% to 95% | 87.2% [82.2, 92.1], 78% to 96% by insert | On average. CT003, CT004 and CT006 fall below 85% and CT013 above 95% |
| Mean-width absolute error at most 15 µm | 8.75 [6.72, 10.54]. Photo-only line 8.74 | Yes, without advantage |
| Larger error where the model cannot tell | 34.3 against 19.1 µm. Same direction on six inserts. CT004 abstained in one photograph, 19.5 against 19.0 µm by the frozen averaging and reversed (20.3 against 20.8) when points are pooled | Yes |

**Other comparators.** Gain over photo-only kriging −0.35 µm [−0.98, 0.24]. The network is 5.10 µm worse than a straight line given the true visible boundary, which no deployed method would have. It is 16.05 µm better than a constant depth. The second pass improves the first by 1.03 µm [0.60, 1.30]. The error is 15.1 µm at visible points. The cannot-tell share is 14%, from 1% to 52% by insert.

![Typical cases, the median case of each insert](examples.jpg)

**Interpretation.** The network's reading of the *visible* boundary costs about 5 µm (19.84 against 15.01). Its second pass moves the first reading to about the straight line and no further, at every gap width ([extra.json](extra.json)). This is consistent with little recoverable evidence beside a patch, with too few labelled inserts, or with label noise near 10 µm. This run cannot separate the three.

![Training curves](training-curves.png)

## Decision and next action

**Inconclusive by the frozen rule. A useful gain of 2 µm is not supported:** both upper bounds are below it.

Do not tune the hidden-part network further on these data. Use interpolation as the default under deposits. Improve the visible-boundary reading, and collect a small set of real same-edge photographs before and after cleaning with two readers. Only those can test the post-cleaning boundary or a comparison with people.

Limits: simulated patches, labels from uncleaned photographs that may count adhesion as wear, one insert geometry, seven tested inserts, one training seed per fold, and the same calibration inserts for three choices.
