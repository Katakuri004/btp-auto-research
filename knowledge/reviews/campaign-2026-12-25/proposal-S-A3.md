# Proposal S-A3: deposit-induced and reader-dependent error in turning flank-wear labels, measured, then propagated only where it can matter

**Campaign 2026-12-25 · draft for independent peer review · not a manuscript.** S-A3 descends from S-A (`candidates-v2.md`) through three novelty attacks (`attack-S-A.md`, `attack-S-A2.md`) and a registered desk screen (`experiments/label-structure-flip`, run 2026-12-25-05, outcome inconclusive). Citekeys and DOIs are those verified in the campaign files. Nothing below has been measured yet.

## 1. Question

For carbide turning inserts, how large is the error in flank-wear labels (VB_B) that comes from (a) adhered material hiding the wear land, and (b) who measures and how the insert is remounted? And does the part of that error that is linked to cutting conditions change the conclusions turning wear-estimation studies report, beyond what iid label noise of the same size would change?

## 2. What is and is not new

**Not new, and cited as the frame:**
- Label errors flip benchmark rankings (Northcutt 2021).
- Annotator-dependent rankings (Maier-Hein 2018).
- Annotation shift as an apparent domain shift (Castro 2020).
- Decision risk under measurement uncertainty, with guard bands (JCGM 106:2012).
- Etching before measurement (Saketi 2019; Hoier 2018/2019).
- Same-corner before/after comparisons of BUE *volume* (Seid Ahmed 2017).
- MSA of tool-wear measurement as a method (Loizou 2015, broaching wear area, snippet-level).
- Ranking robustness of turning methods under *iid* VBmax noise of 5 and 10 µm (Pusma Jurado 2026, Machines 14(11):1378).
- The cleaning effect in milling (Holst 2025: 30 µm → 12 µm discrepancy).

**Not located after five search passes** (lit-E, attack-S-A, attack-S-A2, synthesis, lit-A; turning only):
1. A paired, same-corner ΔVB_B in µm before and after removing adhered material. Latifzada 2013, a turning MSc, proposed it and did not do it.
2. Its dependence on cutting speed.
3. A crossed readers × remounts × repeats × instruments study of turning VB_B, stratified by wear stage and visible deposit.
4. Propagation of *measured, structured* label error, as opposed to iid noise, into a published turning comparison.

**Claimed contribution** (domain-empirical, moderate): items 1–3 as measurements, and item 4 only if items 1–3 produce magnitudes in the range where the registered screen says propagation can matter.

## 3. Why the propagation part is conditional (registered screen result)

In the constructed world of `label-structure-flip` (5000 seeds, valid, design approved after five reviews), the error magnitudes were 8 µm reader offsets, a remount SD ramped to 12.5 µm, and an 8 µm low-speed deposit under-read. **No structure changed** model ranking, cross-speed transfer or replacement decisions by more than its error size alone, tested against a shape-matched control. The thresholds were 10 points or 5 µm.

The only channel near material size was **condition-linked bias learned as a spurious speed slope**:
- deposit −16 µm: rank reversal +0.087, transfer −2.96 µm;
- aligned reader plus deposit: rank +0.076.

Rank reversal exceeded 0.10 when the feature was precise (σx 0.01 mm, reported only).

A pure reader offset was nearly inert for rank and transfer. Its decision effect is textbook gauge bias.

**So propagation (item 4) is worth running only if the measured deposit bias is at least about 16 µm, or aligned with reader offsets.**

## 4. Design

**Phase 1a, deposit bias** (primary; no lathe):
- **Units:** corners of retired carbide turning inserts from the institute workshop, with workpiece material, cutting speed (if logged) and provenance recorded.
- **Groups:**
  - deposit-bearing corners (visible adhesion or BUE, target n ≈ 40–50);
  - an **etch-only control** (target n ≈ 26): corners with no visible deposit given the same cleaning, plus a second cleaning of already-cleaned corners. This bounds removal of WC grains or coating by the cleaning itself (Saketi 2019; Deng 2020, snippet).
- **Measurement:** VB_B is measured by the blinded reader panel before and after a single **terminal** cleaning. The etchant is chosen for the adhered material, for example dilute HCl for steel adhesion, subject to lab safety approval.
- **Estimand:** the mean paired ΔVB_B (deposit group) minus the mean ΔVB_B (etch-only group), with a 95% interval; plus its regression on logged cutting speed where available.
- **Precision:** with an SD of ΔVB of 10 µm, 46 corners give a ±3 µm half-width; 26 per group detect an 8 µm shift with 80% power (α 0.05). The SD is an assumption, and a pilot of 10 corners re-estimates it before the full set.

**Phase 1b, reader and remount components** (same corners and a fresh unworn set):
- About 20 readers (students and lab staff), blinded, in randomised order. Each reads about 30 images, 1–2 h per reader.
- Two remounts and two repeats on a subset, and two instruments (the institute toolmaker's microscope and a low-cost USB microscope), with stage-micrometer calibration.
- REML variance components with intervals:
  - at 20 readers, the SD component is known to about [0.76, 1.46] times its estimate;
  - at 5 readers, to about [0.60, 2.87] times.
- Also a variance function of wear stage, and a deposit interaction.

**Phase 2, conditional propagation** (desk; only if Phase 1a gives at least about 16 µm, or reader and deposit offsets that align):
- Re-run the registered screen with the *measured* components, adding a sweep of the truth speed gain.
- Re-score one published turning comparison. Target: the ExtraDrey sensor ranking of Schibsdat 2026 (ZWF 121(5):385–390, 10.1515/zwf-2026-1068), whose sensor gaps are about 5 µm.
- That needs ExtraDrey images and labels. Downloading them **needs the user's explicit approval**.
- Re-reading ExtraDrey labels measures human-versus-algorithm agreement, because its labels come from a machine-vision program. It must be reported as such.

**Preregistration.** Phase 1 is registered in the repo workflow (hypothesis → pinned code → independent design review) before any corner is read.

Because published turning model gaps are small (about 5 µm in Schibsdat; 0.2–1.7 µm in Wan 2026), a reversal in Phase 2 is *expected* even from modest components. That prior is written down beforehand so a "reversal found" is not oversold.

## 5. Rivals and falsifiers

| Rival | Prediction | Falsifier in this design |
|---|---|---|
| R1. Deposits do not bias VB_B once the boundary is read carefully | ΔVB(deposit) − ΔVB(etch-only) ≈ 0 | The interval excludes values ≥ 4 µm |
| R2. Cleaning, not deposit removal, creates the shift | ΔVB(etch-only) ≈ ΔVB(deposit) | The etch-only control is directly comparable |
| R3. Reader variance swamps everything | Reader SD ≫ ΔVB | The variance components are reported side by side |
| R4. Structured error equals iid error of the same size | Propagation shows no difference | Already supported at literature magnitudes by the screen. Phase 2 tests it only at measured magnitudes |
| R5. The standard already requires cleaning, so the bias is a non-compliance artefact | ISO 3685 §8.3 or Annex G prescribe cleaning | A human reads the standard first. If so, reframe as the bias from the mixed practice actually reported |

## 6. Why a negative result is still useful

- **Phase 1a gives a small ΔVB:** a measured bound that turning studies can cite instead of ignoring deposits, and Phase 2 is skipped as unnecessary.
- **Phase 1b gives a small reader SD:** the label floor that S-C (the A/B reference-cut study) needs to set its useful margin.

Either way, the project gets a measured turning label-noise floor. None was located in the literature.

## 7. Resources and human blockers

- **Equipment:** retired inserts, the institute toolmaker's microscope, a low-cost USB microscope, a stage micrometer, an etchant with a fume hood, about 20 volunteer readers. No lathe.
- **Human-only steps** (cannot be done by the agent):
  1. Confirm access to retired inserts and the microscope.
  2. Lab safety approval for the etchant.
  3. Read ISO 3685:1993 §8.3 and Annex G in the institute library.
  4. Supervisor approval, and consent from readers for anonymised use of their readings.
  5. Approve any ExtraDrey image download.
  6. Read the full text of Tavares 2026 (CAPTCHA-blocked) and Loizou 2015 (403).
- **Open priority checks:**
  - Gültekin 2026 (reference list only read).
  - García-Pérez 2023 (snippets only).
  - The Saidi/Nouioua group (active, turning uncertainty; watch).

## 8. Threats still open

- Retired workshop inserts have unknown histories. Wear stage and deposit are observed, not assigned, so the deposit effect is an observational contrast, not an experiment.
- The cleaned edge is a different measurand, not ground truth.
- The image-only reader component excludes remount and focus.
- The SD assumptions behind the sample sizes have no turning pilot.
