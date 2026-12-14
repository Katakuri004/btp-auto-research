# li2023vibration

- **Full reference:** Li, Chun and Zou, Zhexiang and Duan, Wenbo and Liu, Jiajie and Gu, Fengshou and Ball, Andrew David (2023), *Characterizing the Vibration Responses of Flexible Workpieces during the Turning Process for Quality Control*, Applied Sciences. [DOI](https://doi.org/10.3390/app132312611)
- **Access:** FULLTEXT. [Source read](https://www.mdpi.com/2076-3417/13/23/12611)
- **Process:** Turning.

## Extraction

Used hammer tests to characterize the natural frequencies of chuck, holder and tailstock during an investigation of turning vibration. See Hammer-test paragraph and Fig. 12 (C21).

## Assessment

Precedent for diagnosing structural dynamics. Use a stationary, instrumented test for mount comparability or feature-band justification if the pilot requires it. A flank-wear estimator is outside this paper's aim.

## Diameter and support recheck · 14 December 2026

- **Setup.** Table 1 gives Q235, 22 mm starting diameter, length 215 mm, E = 200 GPa and density 7850 kg/m³. Table 2 gives Kyocera TNGG 160402R-S PR930, f = 0.05 mm/rev, n = 1080 rev/min and ap = 0.25, 0.50 and 0.75 mm. Section 5 describes the CZ6132A lathe and a coated carbide insert. A single constant Vc is inapplicable. Hardness and coolant are UNKNOWN.
- **Signals.** Section 5 describes shaft-mounted triaxial sensing at 3200 Hz and a diameter approaching 12 mm. Section 5.1 reports separate stationary structural measurements. The response analysis uses FFT spectra with smoothing (§5.2). The four support values in Fig. 9 are modelling inputs. Do not read them as four measured fixtures.
- **Rival explanation.** The frequency trend depends on support and axial force (§§4.3–4.5). Section 5.2 reports a peak in the supported case that decreased and then rose below roughly 14 mm. Several bands persist under both clamping conditions. This is evidence against assuming every peak is a free-bar mode.
- **Limits.** The study concerns flexible-shaft vibration and quality. Its fixed-RPM measurements do not validate a constant-Vc sweep or a flank-wear effect. The independent bar count, public signal access and uncertainty on mode identification remain UNKNOWN. A held-out VB model and split are inapplicable. Relevance 3/3 for the [geometry control](../../experiments/order-mode-crossing/runs/2026-12-14-01-diameter-sweep/basis.md). See C97–C98.
