# Domain primer: tool wear in turning (orientation only, NOT citable)

> Everything here is background for the agent. Before any of it appears in writing, find a source, card it and verify it. Seed references at the bottom are unverified leads.

## Wear forms and measurement
- **Flank wear (VB, VBmax)**: abrasion of the clearance face; the most common monitoring target; affects dimensional accuracy and surface finish.
- **Crater wear (KT)**: rake face, driven by diffusion/temperature at high speed.
- **Notch wear** at the depth-of-cut line, **nose wear**, **built-up edge (BUE)**, chipping, fracture, plastic deformation, thermal cracking.
- Typical wear curve: rapid initial (break-in) → steady, roughly linear → accelerated wear to failure. Models often struggle most in the final stage, which matters most for tool changes.
- Tool-life testing for single-point turning tools is standardised in ISO 3685; commonly used carbide criteria are uniform VB ≈ 0.3 mm or VBmax ≈ 0.6 mm (check the standard text before quoting).

## Mechanisms
Abrasion, adhesion, diffusion, oxidation (chemical), plus mechanical/thermal damage. Dominant mechanism shifts with cutting speed and temperature, which is one reason models trained at one condition generalise poorly to others.

## Classical models (useful as baselines or physics priors)
- **Taylor tool life**: V·Tⁿ = C; extended form V·Tⁿ·fᵃ·dᵇ = C. n is roughly lower for HSS and higher for carbide/ceramics.
- **Archard-type wear**: wear volume ∝ normal load × sliding distance / hardness.
- **Usui wear-rate model**: wear rate depends on normal stress, sliding velocity and an exponential temperature term; widely used with FEM simulations of cutting.

## Sensing for tool condition monitoring
- **Cutting force** (dynamometer): strong wear correlation, especially feed and thrust components; expensive and intrusive in production.
- **Vibration** (accelerometers): cheap; sensitive to chatter and setup changes.
- **Acoustic emission**: high-frequency, sensitive to micro-fracture and friction changes.
- **Spindle/feed motor current or power**: cheap, often available from the CNC controller, lower sensitivity.
- **Temperature, sound, machine vision** of the insert or the workpiece surface.
- Multi-sensor fusion is common; the trade-off between sensor cost/intrusiveness and accuracy is an open practical question.

## Signal processing and features
Time domain (RMS, peak, kurtosis, skewness, crest factor), frequency domain (FFT band energies, spectral centroid), time-frequency (STFT, wavelet packet decomposition, EMD/HHT), learned features (CNN on raw signals or spectrograms).

## Model families
Classical: regression, SVR/SVM, random forest, gradient boosting, Gaussian process regression, ANFIS. Deep: MLP, 1D/2D CNN, LSTM/GRU, TCN, attention/transformers. Settings: supervised regression of VB, wear-state classification, RUL prognosis, transfer learning/domain adaptation across conditions, physics-informed and hybrid models, digital twins, uncertainty quantification.

## Common methodological weaknesses to check in every paper
- Random splits of overlapping windows from the same tool (leakage, inflated accuracy)
- One material/condition only, very few tools
- No simple baseline (e.g. wear vs cutting time)
- Metrics without units or without cutting conditions
- Milling datasets presented as general "machining" evidence

## Public datasets (verify process type before use)
- PHM Society 2010 data challenge: milling (CNC high-speed milling cutters, force/vibration/AE)
- NASA Ames milling dataset: milling
- Turning dataset leads with process and release checks are documented in the [ExtraDrey card](../knowledge/cards/schibsdat2026extradrey.md) and the [Vicomtech companion card](../knowledge/cards/debarrena2023brnn.md). Confirm group keys, label origin and timing before modelling.

## Seed reviews

- [Kuntoğlu et al.](../knowledge/cards/kuntoglu2021indirect.md) is a full-text starting point for the sensor taxonomy and vibration confounders. [Siddhpura and Paurobally](../knowledge/cards/siddhpura2013flank.md) is a turning-specific older review checked at abstract level.

### Leads to verify

- Dimla, review of sensor signals for tool-wear monitoring in metal cutting, Int J Machine Tools & Manufacture (~2000)
- Teti et al., advanced monitoring of machining operations, CIRP Annals (~2010)
- Serin et al., review of TCM in machining and opportunities for deep learning, Int J Adv Manuf Technol (~2020)
