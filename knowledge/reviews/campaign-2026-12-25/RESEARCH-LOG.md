# Novelty campaign research log (started 25 Dec 2026)

Persistent log for the "find a defensible novel contribution" campaign. Every iteration appends here. Nothing in this folder is a claim until it passes the criteria below. Citations listed here are only those whose DOI was resolved on Crossref or DataCite by an agent in this campaign; each lit file records the access level actually read.

Review form: a documented narrative/integrative literature review (search logs kept per angle). This is **not** a systematic review and makes no PRISMA claim.

## Stop criteria (fixed before any candidate was generated)

A candidate counts as a defensible contribution only if all six hold.

| ID | Criterion | Evidence required |
|---|---|---|
| Q1 | Novelty | At least three independent adversarial searches (different databases, one patent search, one cited-by chase from the closest paper) find no work with the same process, intervention or comparison, and outcome. The closest work and the exact difference are written down. |
| Q2 | Significance | The answer changes a decision a practitioner or reviewer cares about, and a negative result would still be informative. |
| Q3 | Feasibility | Doable with B.Tech resources: one CNC lathe (access unconfirmed), about 9–12 inserts, low-cost sensors, an optical microscope, a few months; or public data only. |
| Q4 | Rigor | A preregistered plan in the repo format, with a power or sensitivity analysis showing the planned N can detect the stated effect, and controls for the confounds already found in this repo. |
| Q5 | Verified evidence | Every citation resolves; no number is quoted that was not read. |
| Q6 | Independent review | An independent reviewer panel finds no unresolved CRITICAL issue and rates novelty at least "moderate, defensible". |

Skills used at each stage are listed in the iteration entries.

## Iteration 0: starting state (from the repo, not new evidence)

**Project premise.** Paired A/B cut on the same worn insert at each visit: production speed A plus a common reference speed B. Mean VB target, whole-speed holdout, 9 inserts at 3 speeds. Lathe access is unconfirmed.

**Already rejected or weakened (do not repeat without new evidence):**

| Attempt | Outcome | Why it matters |
|---|---|---|
| paired-training-transfer (q-0010, H3) | negative/drop | Pairing gave +0.879 and −0.116 µm against a 5 µm useful margin in simulation. "Pairing improves single-trace transfer" is dead without pilot data. |
| coupon-layer-compliance (M02) | negative/drop | Static layer confound is negligible (R 0.0038–0.1055). |
| energy-inversion (M16) | negative/drop | Direct inversion of one energy formula fails at its verification setting. |
| morphology-and-wear-label (M04) | negative/drop | Image texture match is not a wear boundary. |
| pause-wear-separation (M07) | negative/drop | Thermal attribution from timing alone fails. |
| extradrey-exposure-baseline (M13) | negative/drop | Public sensor archives cannot be aligned to labels for the cohort. |
| order-mode-crossing (M10) | negative/drop | — |
| damping-speed-contrast (M03), time-or-distance (M01), equal-output-growth (M01) | inconclusive | Need physical data. |

**Known closest prior art (repo novelty.md):** Pusma Jurado 2026 (first-part-relative features), Moriwaki 2004 (extra cycles), Kaye 1993/1995 (spindle speed change), Koren 1991, Kisel 2025 (test cut), Werthwein patent WO2023036828A1 (standardized test machining), Lim 2026 (self-referencing, milling), Nouioua 2026 (damping and frequency across edges), Zong 2026 (inspection budgets), Wan 2026 (between-inspection estimation).

**Honest starting assessment.** The repo's main idea is a narrow combination of known ingredients (diagnostic cut + reference normalization + whole-speed holdout). Its own novelty file says "a priority claim remains open". The campaign must either strengthen that claim with evidence or find a better contribution.

## Iteration 1: literature review (in progress)

Skills: ARS deep-research (lit-review mode), paper-lookup, citation-management, scientific-critical-thinking, uncertainty-and-units (metrology angle).

Five parallel search angles, each written to its own file in this folder:

- A: evaluation protocols and label quality (`lit-A-evaluation-labels.md`)
- B: active and diagnostic sensing, with an adversarial prior-art hunt for the A/B idea (`lit-B-active-sensing.md`)
- C: physics-informed and cross-condition models (`lit-C-physics-models.md`)
- D: public datasets and low-cost sensing (`lit-D-datasets-sensing.md`)
- E: VB metrology and label uncertainty (`lit-E-metrology.md`)

### Angle B result (active sensing), received 25 Dec

- **No screened record does the paired A/B design.** Coverage is incomplete: Google Patents was blocked after 5 queries, the OpenAlex budget ran out, and Elsevier abstracts were withheld. Priority stays UNKNOWN.
- **New closest prior art:**
  - Okuma JP5543890B2 cuts at two commanded speeds on the same worn tool and flags wear when the dominant frequency is speed-invariant. It gives a binary flag, not VB. Closeness 2/3.
  - Fanuc US10705000B2 and Avantec DE102020203375A1 compare a test-workpiece cut against a new-tool reference. They were read at snippet level only.
  - With Werthwein, these make pairing A with B "a short step". **This weakens N1 further for K10.**
- **Pereira 2009 (turning thesis):** fewer measurement stops raised mean tool life by up to about 37%. Inspection stops perturb wear, so any design must equalise stops across arms. This also bears on K2 and K6: the act of measuring affects the label history.
- **Effect on candidates.** K10 (the current premise) can at best claim "first empirical benchmark of VB value and cost of a reference observation", with a priority check still owed: Fanuc and Avantec full texts, the Okuma family, and Espacenet CPC B23Q17/09.

### Angle A result (evaluation and labels), received 25 Dec

- **K3 (split inflation) is rejected as a standalone contribution.** Smakova 2026 (*Information*, 10.3390/info17121231, full text read) already compares row-wise, grouped, LOCO and nested validation with conformal calibration. Its VB data are NASA milling. Zhang 2026 (Zenodo, milling) shows random splits reverse model rankings on PHM 2010.
- **"Imperfect labels matter" is no longer novel.** Ting 2026 (IJAMT, 10.1007/s00170-026-19630-0, preprint v2 read) shows the PHM 2010 VB series is smoothed, with no decreases in 2,826 transitions, and argues absolute errors are understated. That is milling and an observational audit. **This narrows K1.** The general point exists. A turning-specific audit **against a measured repeatability floor** has not been located.
- **Not located in the searched corpus:** any turning or milling study that manipulates VB label noise or inspection sparsity as a controlled factor and reports the effect on held-out error, ranking or coverage. Any turning study of interval coverage with a whole speed held out.
- **Unresolved risk:** Gültekin 2026, "Trustworthy Tool Flank Wear Prediction: An Integrity-Aware and Uncertainty-Calibrated ML Framework" (J Mater Eng Perform, 10.1007/s11665-026-15718-6). No abstract could be retrieved. It must be checked before any UQ or label-integrity novelty claim.
- **Overlap to check:** the repo's own `label-thinning-gain` (M06) experiment, which already thins labels in simulation.
- Recall is limited: OpenAlex and Semantic Scholar returned 429s, Springer 503 and Polimi 403.

### Angle C result (physics and cross-condition models), received 25 Dec

- **Meta-research precedent that narrows K1:** Tavares 2026 (J Manuf Processes, 10.1016/j.jmapro.2026.07.068, abstract read) reviewed 122 physics–ML wear studies from 2020–2025. It found within-dataset partitioning in 59.0%, explicit out-of-distribution testing in 31.1%, and no cross-machine validation. An evaluation-audit review therefore exists. K1 survives only if its specific axis, **reported error versus label repeatability**, is not covered there. That needs a full-text check.
- **Sparse optical inspections plus a sensor state-space model is not new.** Park & Ulsoy 1993 did it in turning. Nouioua et al., Zenodo 10.5281/zenodo.24281659 (Dec 2026), describes Archard plus feed force with a Kalman comparator and four inspection intervals; whether it reports coverage is unknown. **K6 and any "between-inspection estimation" idea are at high risk.**
- **Held-out-speed uncertainty is only partly done.** Karandikar 2014 (turning) did Bayesian Taylor updating, but its two predicted speed–feed combinations were inside the calibration set, it predicted end-of-life time, and it checked no coverage. A posterior-predictive VB(t) at a truly new speed, with coverage, has not been located. **This keeps K4 and K5 alive**, but they need turning data with at least 3 speeds and replicated inserts.
- **Additivity under speed changes** is tested, with mixed results: Jemielniak, Pálmai and Memarianpour 2021 report departures; Abeni 2025 reports small effects with unequal time per speed. A matched AB-versus-BA test with replicated inserts and a formal additivity test has not been located. It needs the lathe.
- **No multi-study validation of Taylor/Colding extrapolation** was reported. This is weak evidence for K4's novelty, because the angle was not searched directly.

### Angle D result (datasets and low-cost sensing), received 25 Dec

- **Adversarial answer: no.** Within the bounded search (36 query groups; 22 turning and 15 milling datasets inventoried), no open turning dataset has ≥3 inserts per condition, several speeds, full lives with measured VB, and a dynamometer plus low-cost sensors together.
- **Consequence for K5 and K9.** Public turning data cannot support a speed-holdout coverage test with insert-level replication:
  - ExtraDrey has only one speed cell with ≥3 tools.
  - Vicomtech has 13 tools, but conditions are undocumented, VB is interpolated and only 1-s summary features are released.
  - **K5 on public data is rejected for now (S1).** K9 is also blocked, because mechanism labels per tool are not available.
- **Consequence for K7.** Paired dynamometer and cheap-sensor turning data already exist without wear labels: Mitrović 2025, Denkena DIB 2026, Díaz-Salamanca 2024, CETIM XQuality. "Low-cost versus reference sensing" is not new by itself. K7 stays weak.
- **An open dataset could be a by-product contribution of any lab study.** It would need raw synchronised signals, documented replication across speeds, and flagged measured VB checkpoints. That is a narrow claim, not a headline.

### Angle E result (VB metrology), received 25 Dec

- **Adversarial answer: no.** Within the bounded search, no source measures turning VB repeatability across readers *and* remounts and then shows how it bounds or changes ML errors or rankings.
- **Pieces exist:**
  - Daicu 2022 (turning): 6 operators differ by up to 68 µm locally and 8 µm between zone means.
  - Xiang 2026 (turning): remount SD is 1.7–12.5 µm and **grows with cutting length**.
  - Sassi 2022: instruments agree within ±3–5.2 µm.
  - Yoshida 2026 (milling): pose SD is about 4.4–5.0 µm, with a systematic −7 to −16% bias.
- **Label quality linked to model scores exists only outside turning VB:** Bilal 2024 (milling segmentation, annotator expertise moved mIoU from 0.74 to 0.61). Pan 2026 (milling) and Seemann 2026 (turning) state that GRR is missing.
- **Critical caveat for K2.** That *independent* label noise inflates observed MSE is textbook errors-in-variables theory. A defensible contribution must show that **structured** label error changes **rankings or replacement decisions** beyond what textbook inflation predicts. The structures are stage-dependent (heteroscedastic), reader-specific (systematic bias) and deposit-linked. That is now the core of K2.
- **Magnitude check.** Reported floors (≈2–12 µm remount SD, ≈8 µm between-reader means) are the same order as reported model errors (10.2 µm and 30.9 µm in milling). They are also **at or above the repo's 5 µm useful margin**, which **confirms threat C2 for K10**.
- **Unread:** García-Pérez 2023 (turning, in situ, closed access) is the most important. Non-English literature was not searched.

## Iteration 2: candidates v2, novelty attacks and the first desk screen

Skills used:
- **Candidates:** hypothesis-generation and scientific-critical-thinking (`candidates-v2.md`).
- **Synthesis:** the ARS synthesis-agent (`synthesis.md`).
- **Novelty attacks:** paper-lookup, citation-management and scientific-critical-thinking (attack-S-A, attack-S-B, attack-S-C).
- **Desk screen:** experimental-design and statistical-power.

**Survivors after the literature review:**
- **S-A:** structured label error, measured and then propagated. It merges K1, K2 and K8.
- **S-B:** a multi-study test of speed extrapolation for wear laws (K4).
- **S-C:** the existing A/B design, gated on S-A (K10).

**Rejected in this iteration:** K3 (split inflation), K5 (public coverage), K6 (sparse plus state-space), K7 (cheap vs reference sensor), K9 (mechanism labels). The reasons are in candidates-v2.md.

**Desk screen registered:** `experiments/label-structure-flip` (M06), branch `claude/label-structure-flip`, pinned at commit 8a552dd.
- **What it tests:** S-A's rival R1, that structured error behaves like iid error of equal energy.
- **Size:** 5000 seeds. The count comes from a precision calculation, not a power calculation: 95% half-width ≤0.028 for a worst-case binary difference and ≤0.28 µm for a continuous difference at SD 10 µm.
- **Comparison:** energy-matched iid arms with common random numbers.
- **Thresholds:** rank 0.10, transfer 5 µm, decision 0.10.
- **Margin provenance fixed before review.** The 5 µm margin is a repo convention from q-0010. docs/measurement-decision.md still lists the useful gain as UNKNOWN.
- **Status:** plan fingerprint 5aaadb35…; design review pending.
