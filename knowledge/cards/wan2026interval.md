# Wan et al. · What an inspection can reveal

Jianbiao Wan, Kar Peo Yar, Malcolm Yoke Hean Low, Pengcheng Xia, Ngoc Chi Nam Doan and Chi Xu. *Cutter Flank-Wear Estimation Between Inspections Using Measured Wear Changes and Sensor Signals*. [Version 1](https://doi.org/10.20944/preprints202611.2487.v1), 24 November 2026. **Preprint, no peer review.** FULLTEXT at [Preprints.org](https://www.preprints.org/manuscript/202611.2487), especially §§2.2–2.5, abstract and data statement. Crossref checked.

## Setup and evidence

Hard turning of 100Cr6 on a HAAS ST-10 with ceramic inserts and wet cutting. The eight conditions combine Vc 100 or 140 m/min, f 0.1 or 0.2 mm/rev and ap 0.1 or 0.2 mm (§2.2 and Table 2). Hardness, holder and edge geometry UNKNOWN here. These conditions describe a previous experiment. They do not set project parameters.

- After each cut the authors measured flank wear optically. They retained 28 of 32 runs, 691 cuts. Missing or unusable signal records removed four runs (§2.2). Interpretation as our fixed-zone mean VB and the wear stop criterion remain UNKNOWN.
- Cutting force, tool and spindle vibration and acoustic emission were sampled at 25.6 kHz (§2.2). Raw features and widths require ARTC permission (data statement). Do not confuse the hard turning study with the separate PHM 2010 milling benchmark (§2.5).

## Method, comparison and limits

The authors summed estimated nonnegative changes over inspection gaps. They hid readings between scheduled visits at five or ten cuts, held out conditions or repeat groups and distinguished estimates available at a cut from reconstructions using the next inspection (§§2.2–2.4). Baselines include linear reconstruction and carrying the previous rate forward. The abstract reports 4.4 µm cumulative-wear RMSE for the five-cut unseen-condition online case. It says the trend was more recoverable than individual increments. This is not an alarm delay.

**Leakage risk medium.** Condition splits and train-only scaling help, but the primary training duration followed exploration (§2.3). The authors also report a training-only validation variant. They resampled condition-level comparisons (§2.3) and estimated noise indirectly without repeat optical readings (§2.2). Independent parent identity beyond the reported run grouping is UNKNOWN.

**Relevance 3/3.** C103–C104. Do not claim novelty for withholding intermediate readings. Simulate sparse evaluation only when denser independent labels are available. A future anchor can inform an audit, never an online decision.
