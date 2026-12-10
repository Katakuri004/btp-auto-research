# wang2026csakansformer

- **Full reference:** Shuqiang Wang et al. (2026), *Physics-Driven Deep Feature Fusion: A Lightweight CSAKansformer Architecture for Tool Wear Diagnosis in P25 Turning*, Sensors. [Publisher](https://doi.org/10.3390/s26102937)
- **Access:** FULLTEXT, publisher HTML, §§4.1.1–4.1.2, Table 1 and Figures 4–5.
- **Process and type:** Turning, classification on external data.

## Setup and data

- The authors identify Vicomtech as the dataset. They describe triaxial accelerometers on the spindle and tool holder, periodic optical measurement, and derived wear-state classes (§4.1).
- Full trajectories selected for tools 11, 14 and 15 (§4.1.1).

## Method and evaluation

- Deep feature fusion and wear-state classification. The paper rotates the test set across the three tool IDs, each time training on the other two (§4.1.2, C06).
- **Leakage risk:** Whole-tool outer split as reported. Three tools limit precision. The paper uses a final-pass-percentage criterion to define the severe stage. That retrospective label construction differs from an independently fixed, physically measured VB cutoff.

## Assessment

Precedent for tool-level validation in turning and use of Vicomtech. Establish the exact data version and preprocessing before trying to reproduce the reported results.
