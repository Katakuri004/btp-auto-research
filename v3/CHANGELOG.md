# Changelog: V2 (`proposal-2026-12-27` / `0f1c25c`) → V3

All changes below reside inside `v3/` on branch `feat/v3-metrology-overhaul`. Legacy V2 files (`docs/bachelors-proposal/`, `scripts/`, `knowledge/`, `data/public/`) remain untouched for exact auditability.

---

## Wave 1 — Foundation Fixes (Commits `ed138e6` → `775c3f5`)

### Statistical Design (`v3/stats/`, commit `6e16760`)
- **Fixed Blocker F (`E01`, `control_gate.py`):** Replaced V2's inverted 95% CI control gate (which wrongly accepts `+10 µm` harmful shifts `71.7%–89.4%` of the time at `n_clr=10`) with a 3-state TOST equivalence gate (equivalent / unacceptable / inconclusive) on insert-level means with clustering and outlier/skewness stress tests.
- **Fixed Blocker E (`E02`, `sample_size.py`):** Retired V2's single-mean `±4.00 µm` bug; recomputed true two-group DiD half-widths (`±6.93 µm` indep, `±8.77 µm` clustered normal, `±10.90 µm` Welch insert-t for `24+12`), produced the provisional pilot/main design table (`54/36/8`, recruited `68/45/10`), decomposed V2's `5.62×` click savings (`2.47×` sample size vs `2.28×–2.40×` equal-`n` protocol), and sized predictive cleaning models via Riley et al. (2020) (`350` indep / `560` clustered corners, proving BTP-scale ML must stay exploratory).
- **Added `E11` (`tolerance_sensitivity.py`):** Evaluated `δ ∈ {5, 10, 15, 20, 30} µm` across metrology TUR, sample size, guard-band indeterminacy, and `0.30 mm` ambiguity zone.

### Metrology, Uncertainty & Missingness (`v3/uncertainty/`, commit `ed138e6`)
- **Fixed Blocker H (`E03`, `gum_budget.py`):** Rebuilt full 16-component correlated JCGM 100:2008 GUM budget (`250,000`-draw Gaussian copula MC verification), reconciled the `1.5 µm` vs `5.0 µm` check-landmark gate inconsistency (`2.67% → 23.38%` variance share; `U(k=2) = 10.59 → 11.94 µm` target, `22.19 µm` upper proxy), separated single-state `0.30 mm` vs paired-difference uncertainty, and proved `TUR < 1` at `δ ≤ 10 µm`.
- **Fixed Blocker C (`E12`, `label_uncertainty.py`):** Replaced naive binary `|ΔW_obs| > 15 µm` labels with a JCGM 106-style 3-state guard-band framework (`SIGNIFICANT` / `WITHIN_TOLERANCE` / `INDETERMINATE`), empirical Bayes shrinkage, and explicit selection-bias reporting.
- **Fixed Blocker G (`E10`, `missingness.py`):** Replaced benign complete-case exclusion and unsubstantiated `±50 µm` neighbour envelopes (violated `23.2%–43.8%` under BUE spikes) with a 7-state measurement outcome taxonomy, MCAR/MAR/MNAR bias simulations, Manski bounds, and pattern-mixture tipping points.

### Design, Controls & Safe Rule (`v3/design/`, commit `af05fd3`)
- **Fixed Blocker A (`blocker_A_controls.md`):** Replaced unused-corner chemical controls (`W=0`, intact coating) with a 4-tier control hierarchy and boundary-intersection eligibility rules.
- **Fixed Blocker B (`blocker_B_rq_title.md`):** Separated compound RQ into hierarchical `RQ1`–`RQ4` with conservative title candidates.
- **Fixed Blocker D (`blocker_D_safe_rule.md`, `decision_flowchart_v3.mmd`):** Removed unsafe `else no-clean ok` exit; established conservative default (*retain existing approved inspection practice*) and 5 operational rule states.

### Independent Literature & Standards Audit (`v3/lit/`, commit `7d88f7a`)
- **Caught critical V2 bibliographic bug:** `iso8688_2_1989` in `refs/library.bib` linked ISO `16085` (software risk management) instead of **`16092`** (end milling).
- **Caught critical V2 factual error:** `Holst 2025` workpiece material was `2.4668` (**Inconel 718**), not tool steel.
- **Caught primary-paper & license issues:** `hoier2018topography` is `CC BY-NC-ND 4.0` (not CC-BY); `holmberg2024alloy` §2.5.4 aggressive `37% HCl, ~75 °C, 1 h` recipe recovered; `seidahmed2017volume` Fig. 6 anomaly & `Ni = 8415%` typo flagged; `ahmed2017edge` confirmed zero tool etching & `HRC 70` typo; `Saketi 2019` 40% HF hazard excluded.
- **Added missing core methods refs:** `JCGM 106:2012` (exact DOI without trailing `E`), `ISO 14253-1:2017`, `Riley et al. (2019/2020)`, `van Smeden et al. (2019)`, `Collins et al. (2024)` (TRIPOD+AI).

### Public Dataset Acquisition & Hygiene Audit (`v3/data/`, commit `775c3f5`)
- Acquired & checksum-verified `3.28 GB` across 6 public datasets (`extradrey-v1` selective `3.18 GB`, `zenodo-19239341` full, `ctu-20696006` full, `vicomtech-wear` full, `elte-tcm-46k` previews, `nonastreda-hf` previews).
- **Confirmed core data gap:** zero public paired before/after cleaning turning datasets exist; `zenodo-22098899` restricted; `matwi-kuleuven` SSO-blocked.
- Built specimen-leakage-proof `schema.py` (`assert_no_specimen_leakage`), caught Zenodo's `104 corners ≠ 104 inserts` (`29` prefixes, `17/104` missing `Vbmax`, `21A` label conflict, `2.3% ≤ 0.30 mm`), CTU's `50%` byte-duplicate PNGs, Nonastreda's `71` out-of-sync phase labels, and `12` pytest checks.

---

## Wave 2 — Protocol & Computational Experiments (Commits `657e7c7` → `83a433b`)

- **Protocol & Mechanical Analysis (`v3/protocol/`, commit `657e7c7`):** Added tribological/chemistry analysis (`mechanical_analysis.md`), 18-step blinded SOP with role firewall & 8 pilot gates + INR estimate budgets (`physical_protocol.md`), printable Forms P0–P6 (`recording_templates.md`), and Track 1/2/3 comparison scaffold.
- **Simulation & Label Corruption (`E08, E09, E14`, commit `cc69100`):** Analytic/optical deposit simulator, equal-area morphology sensitivity (`48.1 µm` swing), signed-effect cancellation proof (`78.1%` exceed `15 µm` despite `mean = −0.098 µm`), and Vicomtech 13-fold LOTO corruption study (`10` tests).
- **Vision & Deposit Audit (`E05–E07`, commit `be86634`):** `316/316` ExtraDrey scale-bar engine, `k=11` station justification (`VB_B` mean only, not `VB_Bmax`), Zenodo unit firewall, classical segmentation baselines + IoU-vs-µm mismatch (`Dice 0.990` misses `85 µm` notch), zero `Adhesion=255` audit, ELTE `AUROC=0.297`, and OOD feature shift (`11` tests).
- **Registration Benchmark (`E04`, commit `b6c0359`):** 100% baseline verdict parity (`0/11`, `0/11`, **`4/42` vs V2's `4/30` subset misquote**, `1/42`), static blue scale-bar descriptor-pollution proof (`100%` of inliers on wrong pairs), synthetic known-transform benchmark (`SIFT+RANSAC` `TRE=0.117 µm`), and multi-cue abstention ROC (`7` tests).
- **Exploratory Cleaning Rule (`E13`, commit `83a433b`):** In-domain vs shifted OOD benchmark proving severe sensitivity/cost collapse (`Calibrated HGB` `cost 10:1 = 0.902` vs Always-Clean `0.623`) and verified 5-state `SafeCleaningRuleWrapper` (`16/16` safe adversarial probes; `7` tests).

---

## Wave 4 Track B — Reproducibility Package & Top-Level Synthesis (`v3/`)

- Added master [experiment_manifest.json](experiment_manifest.json) covering all 14 experiments (`E01`–`E14`).
- Added [RESULTS_SUMMARY.md](RESULTS_SUMMARY.md) (incl. `E04` vs `E05` scale-bar reconciliation & `4/42` vs `4/30` fix), [README.md](README.md), [CHANGELOG.md](CHANGELOG.md), [RESEARCH_INTEGRITY.md](RESEARCH_INTEGRITY.md), pinned [requirements.txt](requirements.txt), [run_all_tests.sh](run_all_tests.sh), and [verify_artifacts.py](verify_artifacts.py).
- Filled all `[PENDING E04–E09]` cells in [track_comparison_framework.md](protocol/track_comparison_framework.md) with verified Wave 2 evidence.
- Updated [issue_tracker.md](design/issue_tracker.md) and [issue_tracker.json](design/issue_tracker.json) honestly (`13 closed`, `7 in_progress`, `7 open`, `9 externally_blocked`, total `36` incl. `DATA-04`/`DATA-05` for restricted/SSO datasets) with exact MD/JSON parity.
