# Xiang et al. (2026) · Repositioning in turning metrology

Jiuzhou Xiang, Dirk Stöbener, Sabrina Stemmer, Jens Sölter, Bernhard Karpuschewski and Andreas Fischer. *A robot-assisted optical approach for the in-situ measurement of cutting tool wear development*. Production Engineering 20, article 91. [Publisher](https://doi.org/10.1007/s11740-026-01468-w)

**Access** FULLTEXT, publisher HTML, §§2–4. Primary turning metrology study.

## Experiment and data

- On an NEF 400 lathe, the authors dry turned tempered 42CrMo4 (47 HRC) using PVD multilayer-coated rhombic cemented carbide inserts with a 0.4 mm corner radius. Vc 200 m/min, ap 1.0 mm and f 0.10, 0.15 or 0.20 mm/rev (§3.1). ISO insert identifier and holder UNKNOWN.
- A chromatic confocal point sensor on a robot with linear stages measured the clamped insert after cutting stopped. The evaluation used three parallel profiles 100 µm apart. Each profile contained 500 points at 2 µm spacing (§2, Figs. 2–3). They used the largest local wear width, VBmax. Local sampling and a fixed-zone average answer different questions.
- Five tools appear in Fig. 8. For Tool 1, the authors repeated measurements three times with full sensor withdrawal and repositioning (§4.2). Tool-life criterion, raw image access and released code UNKNOWN.

## Method and evaluation

The profile method fits the undeformed rake surface and unworn edge, then estimates the transition into the worn region. The authors assess repeated geometry and machine disturbance separately from repeatability of the final wear width. Section 4.2 reports six Tool 1 standard deviations of 4.8, 6.1, 1.7, 2.2, 12.5 and 12.0 µm in order of increasing cutting length. The abstract's stated lower endpoint is 2.2 µm. Preserve the discrepancy and use the individual series only with its body-text location (C45).

**Leakage risk** A train/test split is inapplicable to this metrology result. The six states do not provide six independent estimates across tools. The system's reference comparison also involves position mismatch (§4.2). Its reported spread does not establish a calibration tolerance for our optics. Generalization to other measurement methods and the proposed mean VB is UNKNOWN.

## Assessment

**3/3.** Build a separate same-image and no-cut reacquisition check into the pilot. Sample multiple wear stages and preserve the lateral station coordinate to distinguish variation in position from variation in the trace. A useful extension tests whether the measured uncertainty changes the decision to adopt a reference-speed pass.
