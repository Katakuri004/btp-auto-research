# colantonio2024bootstrap

- **Full reference:** Lorenzo Colantonio et al. (2024), *Confidence Interval Estimation for Cutting Tool Wear Prediction in Turning Using Bootstrap-Based Artificial Neural Networks*, Sensors. [Publisher](https://doi.org/10.3390/s24113432)
- **Access:** FULLTEXT, publisher HTML, §§2.1–2.4 and Table 1.
- **Process and type:** CNC turning experiment and bootstrapped model.

## Setup and data

- C45 annealed steel, Weiler E35 lathe, CNMG120404-M3 TP40 insert and DCLN L/R 2020K12-M holder (§2.1).
- Varied cutting speeds over 30 tool trajectories (Table 1). The study acquired dynamometer force and torque and periodically stopped machining for wear measurement (§2.1).
- Target: flank-wear width, VB. The authors describe image-based wear-area identification and mean width (§2.4 and discussion around Figure 5).

## Method and evaluation

- Neural network and bootstrap confidence estimation. The test set consisted of six specifically listed tools from the group that experienced variable cutting speeds (§2.4, C05).
- **Leakage risk:** Outer test holdout is tool-based. Grouping of the internal training/validation partition and the complete normalization fit scope are UNKNOWN in this card. An outer holdout of every trajectory at one prespecified speed was not established from §2.4.

## Assessment

Important precedent for group-level test sets and testing turning wear under variable speeds. Verify exact features, error estimates and dataset access before comparing algorithms quantitatively.
