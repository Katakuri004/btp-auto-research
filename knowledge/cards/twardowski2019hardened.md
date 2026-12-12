# twardowski2019hardened

Paweł Twardowski and Martyna Wiciak-Pikuła, [Prediction of Tool Wear Using Artificial Neural Networks during Turning of Hardened Steel](https://doi.org/10.3390/ma12193091). *Materials* 12(19), 3091 (2019). Crossref and [publisher full text](https://www.mdpi.com/1996-1944/12/19/3091) checked 12 December 2026. Turning, experimental regression.

## Experimental setup

- §2 gives a TUR560E universal lathe, 100Cr6 bearing steel at 61 ± 1 HRC and mechanically retained SNGN120408 MC2 ceramic inserts (Al₂O₃ + TiN). Coating, holder designation and cooling regime UNKNOWN.
- One stated setting in §2 has Vc 180 m/min, n 1400 rev/min, f 0.08 mm/rev and ap 0.1 mm. The study reports these settings together. Within-test actual speed trajectories and diameter histories are UNKNOWN.
- §2 reports corner flank width VBc after each 150 mm pass, by workshop microscope with 0.01 mm resolution. The conventional criterion was 0.3 mm, with tests continued to approximately 0.4 mm. This differs from the proposed mean main-flank VB.

## Data and method

§2 and Fig. 1 describe a threaded three-axis piezoelectric accelerometer on the toolholder and a piezoelectric force platform. The authors used extremes and RMS over 4 s. Sensor model, sampling rate, number of samples and overlap UNKNOWN. Fifteen tips were tested (§2). Continuous target. Single-variable curves and feedforward MLPs with vibration, force or combined inputs are compared (§3). No physics loss identified.

## Evaluation

§3 separates 13 tips for development and two additional edges for validation. It also describes a random 70/15/15 percent sample partition near Table 2. Keep this internal assessment distinct from the additional edges. Within-tip overlap and complete assignment of all windows are UNKNOWN. Leakage risk is high for the internal split if readings from a single history cross partitions. Independent physical insert count UNKNOWN. Table 3 and accompanying text identify the MLP 2-20-1 as the best of the three vibration models on new data. Check error units before quantitative pooling. No confirmed cross-speed evaluation. Uncertainty, reusable code and public dataset UNKNOWN.

## Assessment

Relevance 2/3. A concrete turning comparator that reports both speeds and a time window. The authors discuss the cost of combining force and vibration measurements near Fig. 14. A single nominal condition and a different wear endpoint limit transfer. Use their 4 s only to illustrate a frequency grid. Actual usable duration must come from the pilot. A common cutting speed alone cannot determine RPM without a local diameter.
