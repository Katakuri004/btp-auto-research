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
