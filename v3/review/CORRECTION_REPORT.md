# Correction Report — V2 Baseline (`0f1c25c`) → V3 (`4760089`) (Deliverable M)

**Audit date:** 2026-12-27 · **Verified against:** `HEAD 4760089` (`feat/v3-metrology-overhaul`)  
**Status legend:** `closed` (verified by code, data, reports, & passing tests in `v3/` — *note: legacy V2 files remain intentionally untouched*) · `partial` (computational/design complete; physical/external/proposal step remains) · `externally_blocked` (requires human/library/SSO/restricted-dataset/lab/EHS/quote access) · `open` (genuine unresolved defect on disk, including new Wave 5 catches `ADV-01..14`).

---

## 1. Critical V2 Blockers (`BLK-A`–`BLK-H`)

| ID | Sev | Affected V2 Component | Root Cause | Implemented V3 Correction | Artifact / Test Evidence | Honest Status |
|---|---|---|---|---|---|---|
| **BLK-A** | P0 | `05-methods.tex:12–13` (unused corners as chemical controls; `≤5%` Track B) | Unused corners have `W=0`, undefined `q_j/Δ1`, intact coating shielding Co; `≤5%` lacked boundary-hit exclusion. | 4-tier control hierarchy, 8 non-equivalence dimensions, mandatory `0/11` `p_j±15 / q_j±15 µm` exclusion, Pilot Gates 1–8 (`v3/design/blocker_A_controls.md`, `v3/protocol/physical_protocol.md`). | Complete design/protocol; physical worn-control yield untested (no lab, `RES-01`). | **`partial`** |
| **BLK-B** | P1 | `metadata.tex:3`; `00-front.tex:13`; `01-background.tex:14,27` | Prescriptive *"When Must..."* title overclaimed single-alloy estimation; bundled compound RQ. | RQ1–RQ4 separated by tier; Track 1/2/3 matrix (`v3/design/blocker_B_rq_title.md`, `track_comparison_framework.md`). **Note:** `docs/bachelors-proposal-v3/metadata.tex:3` picks Track 1/2 causal title prematurely before `M1` (`ADV-04`). | Framework verified; final track/title lock awaits supervisor `M1`. | **`partial`** |
| **BLK-C** | P0 | `01-background.tex:14,27`; `05-methods.tex:55` (binary `|Δ1| > 15 µm`) | Pure noise creates 14.1–45.3% false positives, corrupting labels & classifiers. | JCGM 106 3-state guard-band (`SIGNIFICANT`/`WITHIN_TOLERANCE`/`INDETERMINATE`), EB shrinkage, selection-bias reporting (`v3/uncertainty/label_uncertainty.py`, `E12`, `E13`). | `test_uncertainty.py` (`19/19`), `test_e13.py` (`7/7`), `e12_label_uncertainty.json`. | **`closed`** |
| **BLK-D** | P0 | `workflow_tikz.tex:32` (`o5`: *"else no-clean ok"*); `05-methods.tex:55` | Unsafe green skip exit under inconclusive CI or unvalidated rule risks missing `≥0.30 mm` worn tools. | All `no-clean ok` exits removed; 5-state `SafeCleaningRuleWrapper` defaults to `model_validated=False` (`v3/design/blocker_D_safe_rule.md`, `decision_flowchart_v3.mmd`, `E13`). | `test_e13.py` (`7/7`), `0/1,200` skips in default mode, `16/16` safe adversarial probes. | **`closed`** |
| **BLK-E** | P0 | `05-methods.tex:12` (`24` corners, `±4.00 µm`); `07-conclusions.tex:38–51,60` | Single-mean formula omitted control arm, ICC, finite insert `df`, and Riley (2020) sizing. | Reproduced `±4.00` vs. `±6.93 / ±8.77 / ±10.90 µm` DiD; MC verified Welch insert-`t`; equal-`n` click decomposition; `54/36/8` design; Riley (2020) `350/560` (`v3/stats/sample_size.py`, `E02`). | `test_stats.py` (`12/12`), `e02_sample_size.json`. | **`closed`** |
| **BLK-F** | P0 | `06-results.tex:13` (pause only if entire 95% CI outside `±5 µm`) | Inverted burden of proof: accepts `+10 µm` harmful shift **`71.7%–89.4%`** at `n_clr=10`. | 3-state TOST equivalence gate (`90%` CI vs `±δ_eq`) on insert-level means with clustering & stress tests (`v3/stats/control_gate.py`, `E01`). Note: `ADV-10` recommends co-primary bootstrap for skew. | `test_stats.py` (`12/12`), `e01_control_gate.json`. | **`closed`** |
| **BLK-G** | P1 | `05-methods.tex:83,107`; `scripts/deposit_contrast.py:337,491` (`±50 µm`) | Heavy deposits cause MNAR unreadability; fixed `±50 µm` envelope fails `23.2%–43.8%` under BUE spikes. | Modeled MCAR/MAR/MNAR, 7-state taxonomy, Manski bounds, tipping points (`v3/uncertainty/missingness.py`, `E10`), Forms P4/P6. | `test_uncertainty.py` (`19/19`), `e10_missingness.json`. | **`closed`** |
| **BLK-H** | P1 | `05-methods.tex:26` (`5 µm` gate) vs. `:68` (`0.87 µm` reg. term) | `5 µm` gate implies `2.887 µm` (`3.3×` larger); omitted `2 Cov`, optical/treatment terms, single-state vs paired `u`. | 16-component correlated JCGM 100:2008 budget verified by 250k copula MC (`u_c=5.970` vs `5.962 µm`, `Cov=4.588`), reconciled `±5 µm` gate (`23.38%` share) (`v3/uncertainty/gum_budget.py`, `E03`). **Note:** `E11` JSON stale (`ADV-06`). | `test_uncertainty.py` (`19/19`), `e03_gum_budget.json`. | **`closed`** *(E03; see `ADV-06` for E11)* |

---

## 2. Data, Literature, Experimental, Writing & Resource Items

| ID | Sev | Affected Component | Root Cause | V3 Action Taken | Evidence | Honest Status |
|---|---|---|---|---|---|---|
| **DATA-01** | P1 | `02-literature.tex:45` (*"4 of 30 missing-mate trials"*) | Used `CT019_1` subset (`30`) instead of full benchmark (`42=12+30`); omitted `1/42` geometry false select. | Exact `E04` reproduction: `4/42` (`0/12 CT018_1 + 4/30 CT019_1`, 3 targets) + `1/42` geometry. | `test_e04.py` (`7/7`), `baseline_reproduction.json`, `04-preliminary.tex:54`. | **`closed`** |
| **DATA-02** | P1 | `02-literature.tex:45` (R18–R21 scope) | `n=1` edge (`CT017_1`) & `n=2` reused parents cannot estimate field error rates. | Explicitly scoped as diagnostic falsifications across V3 reports & proposal. | `e04_registration/REPORT.md`, `RESULTS_SUMMARY.md`. | **`closed`** |
| **DATA-03** | P2 | `experiments/deposit-boundary/hypothesis.json:10` | Points to superseded `proposal-S-A3-v2.md` (outside `v3/` write scope). | Left untouched intentionally; pending repo-wide sign-off. | `v3/design/issue_tracker.md:33`. | **`open`** |
| **DATA-04** | P2 | `zenodo-22098899` | Restricted-access Zenodo turning archive. | Logged in `dataset_registry.{csv,json}` & `rejected_datasets.md`; no bypass. | External owner approval required. | **`externally_blocked`** |
| **DATA-05** | P2 | `matwi-kuleuven` | Institutional SSO required. | Logged in `dataset_registry.{csv,json}` & `rejected_datasets.md`; no bypass. | Institutional SSO required. | **`externally_blocked`** |
| **LIT-01** | P1 | `bushlya2024ageing` (Fig. 6b) | ScienceDirect / Lund OA returned HTTP 403. | Kept `VERIFIED-ABSTRACT`; numeric Fig. 6b magnitude withheld from V3 prose. | Legal library full-text inspection needed. | **`externally_blocked`** |
| **LIT-02** | P1 | `bertolini2023uvat` (etching text) | Padua OA returned HTTP 403. | Kept `VERIFIED-ABSTRACT`; etching procedure withheld from V3 prose. | Legal library full-text inspection needed. | **`externally_blocked`** |
| **LIT-03** | P1 | `iso3685_1993` (§8.3, Annex G) | Copyrighted standard unread. | Explicitly marked catalogue-only in `tab:standards`. | Licensed/library copy required before pilot. | **`externally_blocked`** |
| **LIT-04** | P2 | Systematic Scopus / WoS search | No dated database query/screening export completed. | Flagged explicitly in `02-gap-rq-scope.tex:9`. | Institutional library access required. | **`externally_blocked`** |
| **LIT-05** | P2 | `knowledge/SOURCES.md` (6 `maybe` items) | Untriaged optical/adhesion records. | Not yet screened in V3. | Outside `v3/` scope. | **`open`** |
| **LIT-06** | P2 | `knowledge/CLAIMS.md` C221–C226; `ISO 8688-2` URL | Abstract-only refs; V2 linked `16085` (wrong ISO!). | `JCGM 100/106` full texts verified; `iso8688_2_1989` fixed to `16092` (`refs_v3.bib`, commit `101a333`). Remaining refs pending in `CLAIMS.md`. | `v3/lit/evidence_matrix.md`. | **`partial`** |
| **LIT-07** | P2 | `Shabani 2017` & forward cited-by chase | Unscreened cited-by items. | Pending literature pass. | `issue_tracker.md:40`. | **`open`** |
| **LIT-08** | P3 | Legacy `refs/library.bib` (`zhao2020specific`, `insperger2007delay`) | HTTP 404 / year mismatch in untouched V2 bib. | Excluded from `refs_v3.bib`; legacy file untouched. | `issue_tracker.md:41`. | **`open`** |
| **EXP-01** | P1 | Pilot worn-control test & stop/go gates | V2 lacked explicit gates. | 8 prespecified Pilot Gates written (`physical_protocol.md §4.2`, `07-validation-mgmt.tex:3`). Unexecuted. | Awaiting lab access (`RES-01`). | **`partial`** |
| **EXP-02** | P1 | Physical fiducial & no-cut repeat | `0/11` CT017 automated datum passes. | `E04` diagnosed bar pollution & validated masked `SIFT+RANSAC` synth (`TRE=0.117 µm`). Physical fiducial pending lab. | `e04_registration/REPORT.md`. | **`partial`** |
| **EXP-03** | P2 | Recording sheet (V2 Table XII) | Missing 7-state, boundary-hit, 5-state, 4-tier fields. | Printable Forms P0–P6 created. | `v3/protocol/recording_templates.md`. | **`closed`** |
| **EXP-04** | P2 | V2 Risk Register (Table X) | Omitted worn-control failure & ML underpowering. | Reflected in `07-validation-mgmt.tex` schedule/risks; standalone legacy Table X untouched. | `07-validation-mgmt.tex:39–51`. | **`partial`** |
| **EXP-05** | P2 | Provisional `δ = 15 µm` | Unconfirmed by supervisor; no sweep. | `E11` sweep complete (`δ ∈ {5,10,15,20,30}`); supervisor sign-off pending (`ADV-06` stale `U`). | `v3/stats/tolerance_sensitivity.py`. | **`partial`** |
| **EXP-06** | P2 | Soft-removal subset (8–12 corners) | Unsized, lacks blinding/order/stylus-damage empirical test. | Design-level inclusion in SOP; empirical test pending lab. | `05-methodology.tex` (`tab:cleaning`). | **`open`** |
| **WRITE-01** | P2 | `24+12` vs Table VI inconsistency | Narrative blurred Track A & B. | Reconciled (`54/36/8`, recruit `68/45/10`; `±4.00` retired). | `06-stats-gum-sizing.tex`, `RESULTS_SUMMARY.md`. | **`closed`** |
| **WRITE-02** | P2 | 4 unused legacy `.tex` files | Left in `docs/bachelors-proposal/`. | Human decision needed; untouched. | `issue_tracker.md:49`. | **`open`** |
| **WRITE-03** | P2 | Flowchart (V2 Fig. 3 TikZ) | Old inverted gate & unsafe `o5`. | Rebuilt as Mermaid (`decision_flowchart_v3.mmd`) + SVG (`fig_decision_flowchart.svg`, HTML PDF only; `.tex` SVG broken `ADV-02`). | `docs/bachelors-proposal-v3/figures/`. | **`partial`** |
| **WRITE-04** | P3 | Blank author/institution/supervisor | Intentionally blank neutral share copy. | Needs human fill prior to submission. | `metadata.tex:5–7`. | **`externally_blocked`** |
| **WRITE-05** | P3 | Windows-only `py -3.12` docs | Non-portable. | Cross-platform `../.venv/bin/python` & `run_all_tests.sh` in `v3/`. **Note:** `08-appendices.tex:37` still wrong (`ADV-03`). | `bash v3/run_all_tests.sh` (`78/78` pass). | **`partial`** *(fix `ADV-03`)* |
| **WRITE-06** | P3 | Legacy `scripts/deposit_contrast.py` | Encodes V2 bugs. | Superseded by `v3/` modules + `experiment_manifest.json` + `verify_artifacts.py`. | `78/78` pytest + `verify_artifacts.py` PASS. | **`closed`** |
| **WRITE-07** | P3 | AI-assistance disclosure | Lacked non-peer-review disclaimer. | Expanded in `v3/RESEARCH_INTEGRITY.md` & `07-validation-mgmt.tex:61`. | Verified on disk. | **`closed`** |
| **RES-01** | P3 | Lab, hardware, EHS, quotes | None secured. | Budget ranges tagged `ESTIMATE`; hard-stop enforced. | Requires institutional procurement & EHS. | **`externally_blocked`** |
| **RES-02** | P3 | Target venue & M1/M2/M3 dates | Undecided. | Milestone gates defined with `[TBD]` dates. | Supervisor/team decision needed. | **`externally_blocked`** |

---

## 3. Newly Identified V3 Review Defects (Wave 5 Adversarial Audit)

| ID | Sev | Component | Root Cause | Required Fix | Status |
|---|---|---|---|---|---|
| **ADV-01** | **P1** | 7 files citing `ELTE AUROC = 0.203` | Transcription drift from `e07_deposit_recognition.json:160` (`0.296875`) | Replace `0.203` → `0.297` (+ `n_pos_tools=2` caveat); rebuild PDF; add JSON parity check. | **`open`** |
| **ADV-02** | **P1** | `docs/bachelors-proposal-v3/` LaTeX bundle | `.svg` passed to `\includegraphics` & excluded by `build.py:27` | Convert 3 SVGs to vector PDF/300 DPI PNG; update `.tex` & `build.py`. | **`open`** |
| **ADV-03** | **P1** | `07-validation-mgmt.tex:59`, `08-appendices.tex:37–44`, `proposal_v3.html` | Stale `66/66` tests (omits `v3/data/test_data.py`), wrong `.venv` path, partial E04 cmd | Update to `78/78`, `../.venv/bin/python`, full E04 reproduction commands; rebuild PDF. | **`open`** |
| **ADV-04** | **P1** | `metadata.tex:3`; `05-methodology.tex` (`tab:cleaning`) | Track 1/2 causal title locked before `M1`; chemical recipes `(TBD)` | Conditionalize title/M1 note; finalize recipes only post-EHS. | **`open`** |
| **ADV-06** | **P2** | `v3/stats/results/e11_tolerance_sensitivity.json` | Uses pre-gate-fix `U=10.13/11.66/21.76` instead of `E03` `11.94/13.26/22.19` | Re-wire `tolerance_sensitivity.py` to ingest `e03_gum_budget.json` & re-run. | **`open`** |
| **ADV-07** | **P2** | `07-validation-mgmt.tex:59` | Overclaims *"Every computational script records git commit SHA"* (`10/16` JSONs omit it) | Clarify folder manifests hold SHA (or embed in every JSON); note `E11` quadrature. | **`open`** |
| **ADV-08** | **P2** | `04-preliminary.tex:66` | Quotes `rf_weak_loto` `ρ=0.831` without `RMSE=150.88 µm` or `ρ_vbmax=−0.040` | Report all 3 metrics side by side. | **`open`** |
| **ADV-09** | **P2** | `04-preliminary.tex:64` / `proposal_v3.html:628` | Omits `E04` vs `E05` scale-bar diff (`+0.74% / +1.65%`) | Add 1-sentence reconciliation note citing `prof.max()` vs `p92`. | **`open`** |
| **ADV-10** | **P2** | `E01` / `E03` priors & skewness | Gamma(`k=1.5`) TOST Type I `0.0901`; `12.5 µm` remount proxy gives `TUR=0.68` | Elevate bootstrap/trimmed TOST; gate main sizing on measured `σ_rem`. | **`open`** |
| **ADV-11** | **P2** | `refs_v3.bib` & `sections/*.tex` | 7 uncited `.bib` keys; 3 unreferenced `\label`s | Cite or prune `.bib` entries; link the 3 labels. | **`open`** |
| **ADV-12** | **P2** | `baseline_reproduction.json` | `exact_parity_with_saved: false` (Windows vs macOS OpenCV jitter) | Retain verdict-only parity assertions & document cross-OS note clearly. | **`partial`** |
| **ADV-13** | **P2** | Legacy V2 files untouched | Reader confusion risk at repo root | Add archival pointer banner to root `README.md` post-approval. | **`open`** |
| **ADV-14** | **P3** | `verify_artifacts.py`, metadata, quotes | No JSON-vs-prose numerical check; blank metadata/quotes | Extend verifier with numeric parity checks; populate pre-submission. | **`open`** |

---

## 4. Honest Status Roll-Up (`BLK` + `issue_tracker` + `ADV`)

- **V2 Critical Blockers (`BLK-A`–`BLK-H`):** `6 closed` inside `v3/` (`C, D, E, F, G, H`), `2 partial` (`A, B` — awaiting physical pilot & M1 title lock).
- **Original 36 `issue_tracker` items (adjusted strictly for Wave 5 findings):** `12 closed` (`WRITE-05` moved to `partial` due to `ADV-03`), `9 externally_blocked`, `8 partial`, `7 open`.
- **New Wave 5 `ADV-*` catches (excl. `ADV-05`, already tracked as `LIT-01..04`):** `12 open` (`3 P1`, `7 P2`, `1 P3`), `1 partial` (`ADV-12`).
