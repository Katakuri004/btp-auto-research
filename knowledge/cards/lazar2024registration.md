# lazar2024registration

- **Full reference:** Eden Lazar et al. (2024), *An Automated Feature-Based Image Registration Strategy for Tool Condition Monitoring in CNC Machine Applications*, Sensors. [Publisher](https://doi.org/10.3390/s24237458)
- **Access:** FULLTEXT, publisher HTML, §§2.3.1, 3.1, 3.3.1–3.3.2 and 4.2.
- **Process and type:** Turning and milling, separable tests of image-based measurement.

## Setup and evaluation

- The study registered tool images and estimated reference edge positions for wear measurement. In the turning validation, two independent experts provided averaged manual wear measurements using a Keyence VHX-950F microscope (§2.3.1, C09).
- Sections 3.3.1–3.3.2 compare optical maximum flank wear for turning images with adhered material. The strategy uses the initial unworn image to establish the reference edge. Section 4.2 compares average flank wear under progressive chipping in a separate milling study (C33).
- **Leakage risk:** An ML split does not apply to the manual/reference agreement comparison. Check any dataset partition details separately before reusing an image model.

## Assessment

Prior art for using image registration and benchmarking against a reference microscope. A low-cost fixture should quantify measurement agreement and repeatability under planned perturbations to extend this line of work.

## Effect of adhered metal, read again on 29 December 2026

Turning AISI 316 with uncoated K313 carbide, Vc 125 to 175 m/min, f 0.075 to 0.100 mm/rev, ap 0.5 mm. Table 10 gives maximum flank wear on four images (C270).

| Image | Manual (µm) | No edge line (µm) | Straight edge line (µm) | Unworn edge, registered (µm) |
|---|---|---|---|---|
| T7, pass 9, mild | 171.55 | 196.65 | 188.85 | 177.13 |
| T7, pass 1, mild to moderate | 76.01 | 101.81 | 87.80 | 75.31 |
| T3, pass 2, moderate chip | 120.64 | 202.23 | 134.49 | 123.43 |
| T2, pass 1, severe chip | 78.80 | 857.04 | 96.86 | 81.59 |

This is a prior measurement of the effect in turning. Do not state that no estimate exists. The study gives no effect on the mean width and no clear control on the same edge.
