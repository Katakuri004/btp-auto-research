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
- **Pereira 2009 (turning thesis):** fewer measurement stops **shortened** mean tool life: 1,095 s with about 11 stops versus 686 s with 2 stops (Table 4.15). [Corrected 25 Dec: the first version of this entry inverted the direction.]. Inspection stops perturb wear, so any design must equalise stops across arms. This also bears on K2 and K6: the act of measuring affects the label history.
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
- **Magnitude check.** Reported floors (≈2–12 µm remount SD, ≈8 µm between-reader means) are the same order as reported model errors (10.2 µm and 30.9 µm in milling). They are also **at or above the repo's 5 µm useful margin**, which **raises the prior on threat C2 for K10; it does not confirm it** [softened 25 Dec after synthesis review].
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

### Synthesis (ARS synthesis-agent) received 25 Dec: `synthesis.md`

The ARS write guard put the file outside the repo, in `btp/phase3_synthesis/`. It was moved here and the empty folder was removed.

**Corrections it forced in this log:**
1. The Pereira direction was inverted. It is now fixed above.
2. "Confirms C2" was softened to "raises the prior".
3. K2's stage-dependence idea rests on **one 3-repeat, non-monotonic series** (C45: 4.8, 6.1, 1.7, 2.2, 12.5, 12.0 µm). The attempt-1 design review said the same.
4. Turning noise floors were compared with **milling** model errors (Pan, Ahangar). Turning-to-turning comparisons are still owed.
5. Tavares reports explicit out-of-distribution testing in 31.1% of studies. That weakens any implied claim that held-out-condition testing is rare.

**Its gap verdict:**
- None of the 15 gaps is strong. Only the public-dataset gap is moderate.
- **No candidate meets Q1 yet.** K1, K2 and K4 had no patent search, and each gap has an unread high-risk record.

**Its ranking:** K2 with K8 is best supported, K1 is a companion section, and K4 is conditional; under-coverage is foreseeable with one insert per speed. The others are rejected, blocked or weakened. This agrees with candidates-v2 (S-A > S-B > S-C).

**Read-first list to try to kill novelty:**
1. The Nouioua manuscripts (observer and telecentric dataset).
2. Gültekin 2026.
3. García-Pérez 2023.
4. The Tavares 2026 full text with the Liu 2026 review.

The S-A attack agent covers items 2–4.

### Novelty attack on S-A (`attack-S-A.md`), received 25 Dec

**Verdict: novelty is domain-empirical only, rated moderate.** Every mechanism S-A wanted to show already exists as a general idea in another field:
- Ranking reversal against label-error level: Northcutt 2021, classification benchmarks. Reader-dependent rankings: Maier-Hein 2018.
- The "apparent transfer failure" from condition-dependent labels is **annotation shift**: Castro 2020, Nat Commun.
- Reference error inflating apparent error: Faber 1997.
- Decision risk at a threshold under measurement uncertainty: JCGM 106:2012, guard bands.

**What remains not located (in turning):**
- A crossed MSA of mean VB with wear-stage and deposit strata.
- A *measured* size of deposit-induced bias.
- Any demonstration of these effects in turning TCM.

**Nearest turning work:**
- Saidi 2026 (Ironmaking & Steelmaking, 10.1177/03019233261514972, abstract read). It ranks replacement *policies* under weighting and measurement uncertainty, reports LOCO errors up to 188% above row-wise CV, and uses one edge per condition. Overlap 1/3. **This group (Saidi/Nouioua) is active: watch it.**
- Denkena 2023 (milling dataset) states a VB uncertainty of about 5 µm without giving a method.

**Targets still unresolved:**
- Gültekin 2026: only the reference list was read (overlap 1/3, "integrity" looks like data corruption).
- García-Pérez 2023: only snippets (binary classifier).
- Tavares 2026: open access, but a CAPTCHA blocked the full text. **A human should open it.**

**Premise problems:**
- The stage-dependence premise rests on one non-monotonic 3-repeat series (C45).
- C34's ≤8 µm between operator means makes rival R2 (GRR too small to matter) credible.

**Revised S-A (S-A2) to carry forward:**
1. **Reframe the claim.** S-A2 does not claim a new phenomenon. It is the first measurement of how large each structure is for turning VB, plus a quantification of when it changes TCM conclusions, citing Northcutt, Castro and JCGM 106 as the general frame.
2. **Add a cleaned-edge reference.** Measure VB before and after removing adhered material on the same corner. That gives a *direct* measured deposit bias, which nobody located has reported for turning.
3. **Add a public-image re-reading arm.** Brili & Ghavi (turning, 104 inserts, 277 images, two-expert ratings, CC licence) and Nouioua telecentric (IEEE DataPort, 10.21227/qrtk-hj33) let several readers re-measure published labels without a lathe or inserts. That isolates the reader component and can re-score a published comparison.
4. Derive the first-order effects analytically next to the simulation; the attempt-1 design review already gives them.

### Novelty attack on S-B (`attack-S-B.md`), received 25 Dec

**Verdict: S-B is rejected as written. It is only narrowly novel, not feasible, and of low significance.**

- **Novelty.** The per-study design already exists. Karandikar et al. fit Taylor on two speeds and checked predicted distributions at untested speeds, some outside the fitted range (JMS 2012, MST 2013, JMS 2021, 10.1016/j.jmsy.2021.03.025). That work is milling and reuses one test campaign. Johansson 2017 (10.3103/S1063457617040074) evaluated Colding on held-out turning points, without intervals. Pooled coverage across many turning studies was not located. Khadka 2025 and Lindström 1989 are unread.
- **Feasibility.**
  - A two-speed Taylor fit has zero residual degrees of freedom, so any interval is an assumption.
  - Extended Taylor and Colding cannot be identified from speed-only series, and Usui needs temperature.
  - Of 45 open-access turning wear papers, 8 (18%) were usable, 2 had replicated tools, and none stated intervals.
- **Power** (statistical-power skill). Distinguishing 90% from 70% coverage needs about 29 independent units (15–20 studies) for 80% power. 90% versus 75% needs about 45–50.
- **What could survive:** a cross-study "extrapolation penalty" curve with leave-one-study-out pooled error, needing 15 or more studies. Its novelty is unchecked, and data scarcity makes it a weak B.Tech bet. **S-B is parked.** It is not the main line.

### Patent attack on S-C (`attack-S-C.md`), received 25 Dec

**Verdict.** No single document anticipates all of S-C: two speeds per visit, a common reference, VB in mm, and held-out speeds. But the method is **very likely obvious** given the documents below, so S-C cannot claim method novelty.

**Documents read in full** (from DEPATISnet; JP and CN texts are machine translations):
- Fanuc US10705000B2: the same fixed test condition each time, with a threshold output.
- Avantec DE102020203375A1: reference cuts on a sacrificial piece. Para. [0078] suggests a low speed plus a speed sweep for flank wear (milling).
- Okuma JP5543890B2: two speeds on one tool, giving a binary flag.
- Werthwein WO2023036828A1: a force reference curve.

**New and close:**
- CN113601264A: turning, variable-feed trial cuts on the worn insert, continuous index in N.
- Ricoh US20230008247A1: a per-cycle test piece with ML.
- US20080161959A1: a two-condition wear coefficient (milling).

**What S-C can still defend:** a controlled turning benchmark of the reference observation's *incremental accuracy and measured cost*, against matched controls. That tests accuracy claims these patents make but never quantify.

**Coverage gaps:** Google Patents was bot-blocked and not circumvented. Description text and native J-PlatPat/CNIPA were not searched. Szecsi 1998 and the EP4121826A1 claims are unread.

### Label screen, attempt 2: design review revise (25 Dec, reviewer design-review-label-25b)

**Main defect.** For offset arms, the signed decision metrics are fixed by arithmetic. A uniform offset b pushes every crossing in the same direction, so delta_vs_shape ≈ −sign(b)·P(true VB within |b| of 0.30 mm). That is the textbook gauge-bias effect from JCGM 106 conformity assessment, not new evidence. Under the attempt-2 rubric, "positive" was close to certain (reader_8) and "negative" could never be reached (reader_16).

**My own truth-only recomputation** (label SD set to 0, 4000 separate truth draws, `tools/truth_only_prediction.py`), done before any outcome:

| Arm | Fold 0 | Fold 1 | Mean over folds |
|---|---|---|---|
| reader_8 | −0.225 | −0.321 | −0.273 |
| reader_16 | | | −0.509 |
| deposit_−8 | +0.225 | 0 | +0.113 |
| deposit_−16 | | | +0.229 |

These agree with the reviewer's approximate values (−0.25, −0.47, +0.12, +0.25).

**Attempt 3** (`runs/2026-12-25-03-structure`, pinned at 4b81e0b):
- For offset arms, the signed metrics come out of the rubric. They become a **positive control** with a frozen prediction: the run is invalid if any realised mean falls more than 0.05 from its prediction.
- Hetero arms keep their signed metrics.
- Disclosures added:
  - (g) The combined anchor equals a −16 µm offset for rank and transfer.
  - (h) Deposit decision contrasts are zero in fold 1.
  - (i) The |error| marginal is approximate for the combined arm's fold-1 training rows.
- The precision bound is now [−2, 2] (half-width 0.055).
- Truncation is described as an oracle window.
- C72 was added to the evidence.
- The reader_0 check now also covers the decision arrays.
- Per-fold output is added.
- 'milder' is now recorded for doubled arms too.

**A methodological lesson for S-A2:** the effect of a constant reader offset on a threshold decision is already textbook (JCGM 106 guard bands). Any S-A2 paper must therefore present its decision-risk results as *inputs* measured for turning (the size of b and its dependence on stage and deposit), not as a new decision-theory result.

### Label screen, attempt 3: design review revise (25 Dec, reviewer design-review-label-25c)

**Defect.** For an offset arm, the *unsigned* decision contrast against the shape control is also fixed by truth geometry: for reader_16 it is ≈ +0.064, which is above the 0.05 half-threshold. Negative was therefore unreachable. A second finding: for reader and deposit arms, the truncated metrics equal the full ones exactly, bit for bit.

**My recomputation** (self-contained `tools/truth_only_prediction.py`, 16000 draws, label SD 2 µm; SD 0 differs by ≤ 0.005):

| Arm | Unsigned | Signed |
|---|---|---|
| reader_8 | +0.008 | −0.270 |
| reader_16 | +0.066 | −0.506 |
| deposit_−8 | −0.004 | +0.113 |
| deposit_−16 | −0.011 | +0.233 |
| combined, offset-only component | −0.015 | — |

These agree with the reviewer's values within the Monte Carlo error.

**Attempt 4** (`runs/2026-12-25-04-structure`, pinned at ed6b7a6):
- Reader and deposit arms: the rubric is **rank and transfer only**. All their decision metrics become a positive control, with band 0.02.
- Combined: rank, transfer and both unsigned decision metrics.
- Hetero: all six metrics.
- Exact identity checks are added.
- The proposal change is stated for the case where only doubled arms get calls.
- The unswept truth speed gain is listed as limitation (k).

**Lesson (critical-thinking).** Three design reviews in a row found the same structural point: *for a pure offset, every replacement-decision consequence is arithmetic.* Only model-mediated conclusions (rank, transfer) and wear-dependent precision (hetero) can carry structure-specific evidence. That narrows S-A2's propagation claim to those two channels. The decision-risk part of S-A2 is a JCGM 106 application with measured inputs.

### Novelty attack on S-A2 (`attack-S-A2.md`), received 25 Dec

**Per-component verdicts:**
- **(i) Crossed MSA of turning VB_B** is partly pre-empted as a method. Loizou 2015 ran an MSA with operators × wear levels on broaching wear *area*; only snippets were read. The crossed reader × remount × repeat × instrument design with stage and deposit strata, on turning VB_B, was **not located**. Loizou must be cited.
- **(ii) Cleaned-edge reference** is partly pre-empted as a procedure:
  - Etching before measurement is routine (Saketi 2019; Hoier 2018/2019).
  - A same-corner before/after comparison was done for *volume* (Seid Ahmed 2017).
  - Latifzada 2013 (turning MSc, Sandvik-sponsored) *proposed* re-measuring VB after etching but did not do it.
  - A **quantified paired ΔVB_B in µm was not located** for turning. Holst 2025 (milling) is the only quantified cleaning effect.
- **(iii) Public-image re-reading** was not located. But **Brili is unsuitable**: it has VBmax only, a single measurer, 2 of 87 labels ≤ 0.3 mm and no conditions. Nouioua has no published comparison. **ExtraDrey with Schibsdat 2026 (ZWF 121(5), 10.1515/zwf-2026-1068)** is the viable target: turning, several Vc, and a published sensor ranking with gaps of about 5 µm (forces 9.68 µm MAE versus about 15 µm for other sensors). Its labels come from a machine-vision program, so re-reading measures human-versus-algorithm agreement.
- **(iv) Consequences** are partly pre-empted. **Pusma Jurado 2026** (Machines 14(11):1378, 10.3390/machines14111378, Swiss-type turning) already tested ranking robustness under **iid** VBmax noise of 5 and 10 µm. Measured *structured* error, decision risk with a measured u(VB) structure, and cross-speed transfer were not located.

**Critical issues it raised, all accepted:**
1. "First to test whether label noise changes turning rankings" is **false**. The claim must be "first with *measured, structured* error", and the iid arm replicates Pusma Jurado's approach. If structured equals iid at equal energy, (iv) collapses into their result. That is exactly what the label screen tests.
2. **A cleaned edge is a different measurand, not ground truth.** Etching can remove WC grains or coating (Saketi 2019; Deng 2020, snippet only). Cleaning must be **terminal**, and an **etch-only control** (corners with no visible deposit, or a second clean) must bound the cleaning artefact.
3. An image-only reader estimate excludes the remount and focus components.
4. **ISO 3685:1993 §8.3 and Annex G are unread.** If the standard prescribes removing adherent material, (ii) measures the bias from *not following* the standard. **A human must read it from the institute library.**
5. Published turning model gaps are small (about 5 µm in Schibsdat; 0.2–1.7 µm in Wan 2026), so a reversal under measured reader components of ≤ 8 µm is *expected*. That prior must be preregistered so a "reversal found" result is not oversold.

**Resulting candidate S-A3.** The most defensible wording, to be finalised after the label screen:
> For carbide turning inserts: (a) a crossed measurement-system study of VB_B (readers × remounts × repeats × two instruments, stratified by wear stage and visible deposit); (b) a paired, terminal, etch-controlled estimate of the deposit-induced VB_B bias and its dependence on Vc; (c) propagation of the *measured* structured components, against the iid noise used by Pusma Jurado 2026, into the published ExtraDrey sensor ranking (Schibsdat 2026) and into JCGM 106 replacement risk at VB_B = 0.3 mm.

Novelty is moderate and domain-empirical. Parts (b) and (c) carry it. Part (a) is a necessary input, not novel alone.

### S-A3 Phase 1 precision (statistical-power skill, 25 Dec; precision planning, not post-hoc power)

**Between-reader SD.** The 95% CI for an SD component from k readers, as a multiple of the estimate (chi-square, df = k − 1):

| Readers | 95% CI |
|---|---|
| 5 | [0.60, 2.87] |
| 10 | [0.69, 1.83] |
| 20 | [0.76, 1.46] |
| 30 | [0.80, 1.34] |

**Consequence.** The "≥5 blinded readers" in candidates-v2 **cannot estimate the reader component usefully**. An 8 µm estimate would mean anywhere from 4.8 to 23 µm. About 20 readers are needed for roughly ±30–45%. That is feasible for a B.Tech: classmates and lab staff as readers, about 30 images each, 1–2 h per reader. The reader is the cheap, high-count unit. The between-reader *offset* of one specific pair (training reader against test reader) is estimated much more precisely, from many corners.

**Paired deposit shift ΔVB_B** (n corners for a 95% half-width h, with SD of ΔVB = s):

| s (µm) | h = 2 µm | h = 3 µm | h = 5 µm |
|---|---|---|---|
| 5 | 27 | 14 | 11 |
| 10 | 99 | 46 | 19 |
| 15 | 219 | 99 | 38 |

**Against the etch-only control** (two-sample, 80% power, α = 0.05), n per group:
- Shift 8 µm: 8 per group at s = 5 µm, 26 per group at s = 10 µm.
- Shift 4 µm: 26 per group at s = 5 µm, 100 per group at s = 10 µm.

**Feasible target:** about 40–50 deposit-bearing retired corners plus about 26 etch-only corners. That resolves an 8 µm shift and gives a ±3–5 µm interval on the mean. Retired workshop inserts are plentiful, but **availability and the etchant and safety approval are human checks**. The s values are assumptions: the only anchor is Holst 2025 (milling, 30→12 µm discrepancy); there is no turning pilot.

### Label screen, attempt 4: design review revise (25 Dec, reviewer design-review-label-25d)

The reviewer verified the pin, the positive control (it matches the frozen JSON exactly; the 0.02 band is about 4.5–5.8 SD), the rubric lists, decide() and the exact identities. All three requested changes are **text corrections**:

- **R1, a real conceptual error in my disclosures (b) and (g).** Deposit and combined are **not** reader-equivalent against the shape control. The fold-1 learned speed slope (learned shift = |bd|) adds a curvature term C(|bd|) = E|r − bd| − E|r| > 0, which a pure reader offset does not have. At a residual RMS of about 25 µm, C is about 1 µm (deposit −8), 4 µm (deposit −16) and 3 µm (combined). So deposit rank and transfer are **distinct evidence** for S-A claim 3 (a learned spurious speed effect).
- **R2.** The negative branch is narrow. All doubled-offset transfer contrasts must be below 2.5 µm, which needs a fold sign imbalance D of about 0.09–0.16, and every hetero_25 decision metric must be below 0.05. The hetero decision metrics are model-free. The truncated variant is positive by construction to first order.
- **R3.** Stale wording.

**Attempt 5** (`runs/2026-12-25-05-structure`, pinned at 9633bd0):
- Text corrections.
- Reporting additions:
  - per-fold MAE of both controls;
  - MAE contrasts;
  - the learned shift against clean;
  - two reported-only hetero arms starting at 4.8 µm, C45's first value.
- A 10-seed execution test reproduced **all 990 attempt-4 summary blocks bit for bit**, so the world, rubric and RNG are unchanged.

**Process note (critical-thinking):** four revise rounds is a lot. Each one, however, removed a real way the rubric could be decided by arithmetic or construction rather than by structure. The design now separates:
1. **known arithmetic**, the JCGM 106 gauge-bias decision effects, kept as a positive control;
2. **model-free construction effects**, the hetero decision metrics, disclosed;
3. **model-mediated structure effects**: rank, transfer, and the learned-slope curvature for deposit.

Only item 3 can carry a claim that structure matters beyond its magnitude. This is also exactly the framing S-A3's propagation part needs.

### Label screen result: attempt 5 approved and run (25 Dec)

Design review 05 approved the design (reviewer design-review-label-25e). Its 5 recommendations do not block the run.

**Mode label fix.** The plans declared `mode: simulation`, which research.py rejects, so it was corrected to `synthetic` in all 5 plans. An independent agent (design-review-label-25f) verified that the change was byte-only and amended each review's plan_sha256 with an `amendments` note. Preflight then passed at design commit 6b42716.

**Run.** 5000 seeds, 141 s, and every validity check passed:
- The energy match was within 0.97%.
- All 8 positive-control values were within 0.006 of the frozen predictions.

**Outcome: INCONCLUSIVE.** No anchor arm had a harm or milder call against the shape control.
- **Unresolved** (interval between half the threshold and the threshold):
  - combined rank +0.076 [0.068, 0.084];
  - deposit_−16 rank +0.087 and transfer −2.96 µm;
  - hetero_25 truncated decision +0.053. This one is positive by construction, as pre-stated; with a 4.8 µm ramp start it is +0.042.
- **Small:**
  - reader_8: rank +0.018, transfer −0.10 µm;
  - deposit_−8: +0.038, −0.72 µm;
  - hetero_12.5: all within 0.032.
- **Secondary, reported only:** at feature SD 0.01, rank reversal exceeds 0.10 for deposit_−16 (+0.141) and combined (+0.121).

**Interpretation, under the frozen mapping:**
- **No harm claim at literature magnitudes.**
- The only channel close to material size is the **condition-linked deposit bias learned as a spurious speed slope**. Its sign and size match the pre-stated curvature arithmetic.
- A pure reader offset is nearly inert for rank and transfer, and its decision effect is textbook gauge bias.
- **Consequence for S-A3:**
  - part (b), the measured deposit bias, becomes the primary target;
  - part (c), propagation, is conditional on a measured bias of at least about 16 µm or alignment with reader offsets.

result.json and REPORT.md were committed at 91ff578. The independent result review is running.

### Label screen: result review revise (25 Dec, reviewer result-review-label-25)

The reviewer's own code, which does not import structure.py, matched summary.json to 3e-14 on the documented random streams. With fresh streams at 5000 seeds the largest |z| was 1.73 and every call was the same. **The inconclusive outcome stands and nothing needs to be rerun.** The reviewer did find **overclaims in my report**:
- **R1.** "Does not change a conclusion" was too strong. The correct statement is "inconclusive, no harm call at σx 0.03". The gauge-bias signed effects were excluded from the rubric, but they are present: combined +0.41. At σx 0.01, combined rank [0.112, 0.131] clears 0.10.
- **R2, a mechanism error of mine.** I attributed the rank effects to the learned slope. In fact about half of them come from fold 0, where no slope is learned. The channel is a **coherent negative test-label offset**, where test labels read lower than training labels. Only positive reader offsets were in the design. The reviewer's reader_−16 probe gave +0.072, a sensitivity check only.
- **R3.** The transfer contrasts are negative because the **shape controls** distort transfer more. The arms' own distortion is ≤ 0.39 µm, so iid reasoning *overstates* transfer distortion. The learned-slope curvature shows up in the fold-1 MAE contrasts (+4.27, +3.43, +1.40 µm), which match the arithmetic.
- **R4 to R7.** Wear-dependent SD stays a precision target. Sample sizes are now attributed to their planning source. Two rounding errors were fixed. Limitations were added: offset sign, clean-gap dependence, σx sensitivity, and what the transfer contrast means.

The revised text is committed at 0aa30a6, and a re-review is running.

**Consequence for S-A3:** Phase 1b must measure the **sign** of train-to-test reader offsets, not only the reader SD. The deposit question becomes "do deposits make labels read *lower*?" A negative bias is the direction that matters.

### Peer review of S-A3 (`peer-review-S-A3.md`): REVISE (major), received 25 Dec

**Novelty.** Moderate and defensible **only for item 1**: a measured, same-corner ΔVB_B with an etch control, in turning. The reviewer ran three targeted searches and none pre-empted it. Items 2–4 are weak.

**CRITICAL issues:**
- **C1.** The §3 gate rested on my pre-correction reading of the screen. The gate quantity has to be the train-to-test offset (a speed contrast plus signed reader offsets), not the pooled mean. "≥16 µm" is sub-threshold and depends on parameters that were not swept.
- **C2.** The precision was wrong:
  - ±3 µm was a one-sample figure; for the two-group estimand it is ±4.9 µm.
  - The R1 falsifier would succeed only 35–60% of the time.
  - SD 10 µm is unanchored: a realistic value is 15–20 µm, because each ΔVB contains two remounts.
  - Corners within an insert are pseudoreplicated.
- **C3.** There was no reading rule for obscured boundaries, no unreadable flag, no verification that removal worked (C70: a residual layer persisted on 316L), and no independent deposit grading.

**IMPORTANT:**
- **I6.** S-A3 duplicates the existing hold hypothesis `experiments/deposit-boundary` (M05).
- **I5.** ExtraDrey labels are VB_Max from machine vision, so they cannot carry Phase 2.
- **I7.** Four citations were misused or under-tagged (Saketi, Deng and others).

**Stop criteria, item by item, per the reviewer:**
- Not met: Q4 rigor, Q5 verified-evidence use, Q6 review.
- Partly met: Q1, Q2, Q3.

**My recomputation of C2** (statistical-power skill; clustered two-group design; DEFF = 1 + 2·ICC):

| Scenario | 95% half-width | TOST ±5 power | Power to detect 8 µm |
|---|---|---|---|
| 46/26 corners, SD 15/5, ICC 0.3 | 7.1 µm | 0.00 | 0.61 |
| 99/60 | 4.3 µm | 0.50 | 0.96 |
| 150/90 | 3.4 µm | 0.79 | 1.00 |

**The reviewer was right.**

**Response: `proposal-S-A3-v2.md`**
- The claim is narrowed to item 1.
- The gate is withdrawn until a registered desk sweep sets it numerically.
- The target is 99 deposit corners from at least 33 inserts, sized for detection; equivalence is a stretch goal.
- A within-corner second-clean control is added.
- A pilot rule is added, using the upper 80% limit of the pilot SD.
- A preregistered reading protocol is added (8 points).
- The study is framed as M05's next attempt. **The merge or supersede decision belongs to the team or integrator.**

> **Superseded:** the "S-A3 Phase 1 precision" section above (one-sample, SD 10 µm, no clustering) has been superseded by the clustered two-group table in `proposal-S-A3-v2.md` §3, after peer review C2. The earlier text is kept unchanged as history.

### Label screen: result approved (25 Dec)

- The re-review (result-review-label-25) **approved** the result at result commit fa1b258. The conclusion is **inconclusive / retest**, with no harm call at literature magnitudes in the constructed world at σx 0.03 mm.
- Both earlier reviews are kept as `result-review-0{1,2}-superseded.json`. `research.py check` passes with 36 hypotheses and 40 attempts.
- Ledger status: `HOLD label-structure-flip (M06) - inconclusive / retest (reviewed)`.

---

## STOP DECISION (25 Dec 2026)

**The campaign stops here. Every remaining step needs a human input or decision.** Each criterion was judged against the bar fixed at the start, before any candidates were generated.

| Criterion | Status | Evidence | What is missing |
|---|---|---|---|
| Q1 Novelty | **Partly met, for item 1 only** | Item 1 (paired same-corner ΔVB_B with an etch control, turning) was not located in lit-E, attack-S-A, attack-S-A2 or three peer-review tests. These used Crossref, CORE, Europe PMC, DataCite/Zenodo and WebSearch, plus DEPATISnet patents for S-C and cleaning patents (DE102012106139B4). | A cited-by chase from Latifzada 2013 and Seid Ahmed 2017 was not done, because the OpenAlex and S2 budgets were exhausted. The Loizou 2015 and Tavares 2026 full texts were blocked (403/CAPTCHA). ISO 3685 §8.3 is unread. |
| Q2 Significance | **Met for item 1** | Both outcomes are informative. A measured deposit bias gates propagation and sets S-C's label floor. A bounded small bias is a citable precision bound. | — |
| Q3 Feasibility | **Conditional** | No lathe is needed. About 99 deposit corners from ≥33 retired inserts, a microscope, an etchant and about 20 readers. | Human checks: insert access with job data, etchant safety approval, reader consent and supervisor approval. |
| Q4 Rigor | **Design-level only** | v2 has a clustered precision table, a TOST stretch goal, a pilot rule, a reading protocol and a within-corner etch control. | Not registered. It needs M05 reconciliation, a registered desk sweep to set the gate, and an independent design review. |
| Q5 Verified evidence | **Partly met** | Every DOI cited in the campaign files was resolved on Crossref/DataCite by the agents. | Peer review I7 found four misused or under-tagged citations, which must be fixed before any manuscript use. No new CLAIMS.md rows were added; the integrator owns the ledger. |
| Q6 Independent review | **Not met for the final plan** | v1 got major revision. v2 addresses C1–C3 at the design level. | A fresh independent review of v2, after the human preconditions. |

### What the campaign established

1. **Rejected or parked candidates**, with documented reasons:
   - **K3:** pre-empted (Smakova 2026, Zhang 2026).
   - **K5:** no data.
   - **K6:** pre-empted (Park & Ulsoy 1993; Nouioua 2026).
   - **K7:** paired datasets exist.
   - **K9:** blocked.
   - **S-B:** pre-empted by Karandikar per study. A two-speed Taylor fit has zero residual degrees of freedom, only 8 of 45 papers were usable, and 15–20 studies would be needed.
   - **S-C:** method obvious from the Okuma, Fanuc, Avantec and CN113601264A patents. Only a controlled benchmark of incremental value can be defended.
2. **A registered, independently reviewed desk screen** (5 design reviews, 2 result reviews). At literature magnitudes, structured label error gives no harm call beyond its size. The near-threshold channel is a coherent shift of the held-out residuals from condition-linked or train-to-test offsets. Gauge-bias decision effects are textbook (JCGM 106).
3. **One surviving contribution:** the same-corner deposit-induced VB_B bias in turning, with an etch control. Its novelty is moderate, domain-empirical and defensible. It is folded into `experiments/deposit-boundary` (M05).

### Next steps, in order

1. **Human:**
   - Confirm access to retired turning inserts with recoverable material and Vc, and to the institute microscope.
   - Get etchant safety approval.
   - Read ISO 3685:1993 §8.3 and Annex G.
   - Get supervisor approval and the reader-consent plan.
2. **Team or integrator:** decide whether S-A3 v2 becomes M05's next attempt or supersedes it, and record the decision in `knowledge/DECISIONS.md`.
3. **Agent:**
   - Register the desk gate sweep (negative reader offsets, truth speed gain, σx) through the repo workflow.
   - Then register M05's attempt from v2 and request an independent design review.
4. **Agent, when the APIs reset:**
   - Run a cited-by chase on Latifzada 2013 and Seid Ahmed 2017.
   - Read Gültekin 2026 and García-Pérez 2023 if they become accessible.
   - Fix the I7 citation uses.
5. **Human, optional:** get the Tavares 2026 and Loizou 2015 full texts through the library.

### Tools disclosure

Skills used on this campaign:
- **ARS:** deep-research in lit-review mode, and synthesis-agent.
- **K-Dense:** paper-lookup, citation-management, scientific-critical-thinking, hypothesis-generation, experimental-design, statistical-power, uncertainty-and-units and peer-review.

If any of this material reaches a manuscript, the K-Dense skills ask to be cited as: Kassis, T., Agarwal, V., He, Y., Patel, D., & Brueckner, A. M. (2026). *Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents.* arXiv:2609.00065. That reference is taken from the skill text. **Verify it against the arXiv record before use.**

### Team decision (25 Dec, the user, in chat)

**Decision: S-A3 v2 becomes M05's next attempt. It does not supersede M05.**

Recorded in:
- `knowledge/DECISIONS.md`.
- `experiments/deposit-boundary/hypothesis.json`: `next_action` now points at v2, and `closest_work` and `rival` were added.

M05 stays on hold (`ready: false`) until the human preconditions are met. The practical allowance in mm is still UNKNOWN and must be set before design review.
