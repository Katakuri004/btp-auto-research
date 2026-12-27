# Baseline Audit of Proposal V2 (`proposal-2026-12-27`, commit `0f1c25c`)

**Track:** Wave 1 Track 3 — Research Design Audit  
**Repository:** `btp-auto-research`  
**Audited commit / tag:** `0f1c25c` (`0f1c25cd4e53de23e03c685e95d075366522ed0e`, annotated tag `proposal-2026-12-27`, dated 2026-12-27 05:23:19 +0530)  
**Predecessor audited by jury review:** `ea3f25f` (`ea3f25f154ca770dcc01d76ecb0ffd43190013e9`, 31-page draft audited in `knowledge/reviews/jury-2026-12-27/audit.md`)  
**Audit scope:** Exact line-level verification of every defect, internal inconsistency, citation/evidence gap, benchmark discrepancy, and missing physical resource in Version 2 (`docs/bachelors-proposal/`, `scripts/deposit_contrast.py`, `knowledge/STATE.md`, `knowledge/reviews/ref-check.md`, and referenced `experiments/` records).  
**Status note:** No source files outside `v3/design/` were modified. No physical inserts have been collected, machined, treated, or measured.

---

## 1. Executive Summary

Proposal V2 (`proposal-2026-12-27`) made genuine structural progress over the 31-page `ea3f25f` draft (shortened to 9 balanced A4 pages, replaced repeat-treatment $D$ as primary with $\hat{\theta}_{\mathrm{DiD}}$, documented the folded-normal noise floor, added a paired-difference GUM table, removed the synthetic model-ranking narrative, and added EHS/schedule/risk tables).

However, **V2 is not ready for laboratory execution, preregistration, or confirmatory claims**. It contains **8 design/methodological blockers (BLK-A through BLK-H)**, **1 exact benchmark-denominator misquotation** (`4 of 30` vs. repo's `4 of 42`), **1 internal control-vs-sizing mismatch** (`24 + 12` Track A vs. balanced-only Table VI), **1 registration-residual vs. gate inconsistency** ($0.87\,\mu\mathrm{m}$ vs. $5\,\mu\mathrm{m}$), **4 uninspected legacy `.tex` files on disk**, **multiple abstract/catalogue-only or HTTP-403 sources**, and **zero secured physical resources**.

---

## 2. Repository State & Active File Inventory

### 2.1 Git & Proposal Build State
- Active `HEAD` at audit start: `0f1c25c` (tag `proposal-2026-12-27`).
- `git log` history: `0f1c25c` (9-page V2) ← `fa351c6` (jury audit) ← `ea3f25f` (31-page draft) ← `56fc040` ← `3513b99`.
- `docs/bachelors-proposal/main.tex` loads 10 section files (`00-front.tex`, `01-background.tex`, `02-literature.tex`, `03-synthesis.tex`, `05-methods.tex`, `06-results.tex`, `07-conclusions.tex`, `08-appendix.tex`, `10-bibliography.tex` + `settings.tex` + `metadata.tex`).
- **Four unused legacy `.tex` files remain on disk** (excluded from `main.tex` per `docs/bachelors-proposal/README.md:46` and `knowledge/STATE.md:17`):
  - `docs/bachelors-proposal/sections/02-process.tex` (65 lines)
  - `docs/bachelors-proposal/sections/02-monitoring.tex` (52 lines)
  - `docs/bachelors-proposal/sections/04-objectives.tex` (29 lines)
  - `docs/bachelors-proposal/sections/09-register.tex` (65 lines)
  *(Verification: `grep -n "02-process\|02-monitoring\|04-objectives\|09-register" docs/bachelors-proposal/main.tex` returned zero matches.)*

### 2.2 Library, Claims, and Archive Totals Verified on Disk
| Ledger | V2 Reported (`STATE.md` / `02-literature.tex`) | Verified on Disk | Match? |
|---|---|---|---|
| `knowledge/SOURCES.md` total screened | 209 (87 include / 41 exclude / 81 pending) | **87** ` | include | `, **41** ` | exclude | `, **81** ` | maybe | ` (sum = 209) | Exact match *(Note: a naive grep for `include` returns 88 because `hoier2019microstructure`, row 77, has the word `included` in its exclusion rationale.)* |
| `knowledge/CLAIMS.md` total verified | 226 (174 full-text / 52 abstract) | **174** `VERIFIED-FULLTEXT`, **52** `VERIFIED-ABSTRACT` (sum = 226) | Exact match |
| `knowledge/reviews/ref-check.md` | 77/84 OK (7 documented exceptions) | 77 OK, 6 MISMATCH, 1 NOT FOUND (`zhao2020specific`, HTTP 404, uncited in V2) | Exact match |
| Proposal cited entries | 24 (15 full-text, 5 foundational, 2 ISO, 2 HTTP 403) | 24 keys; note `C218–C226` are **all** `VERIFIED-ABSTRACT` (9 rows = 5 foundational + 2 ISO + 2 HTTP 403) | Exact match |
| Archive computational runs | 36 hypotheses (26 results, 10 hold); 40 plans, 36 results (17 pos / 11 neg / 7 inc / 1 inv) | Consistent with `jury-2026-12-27/audit.md` | Consistent |
| Physical inserts collected/measured | 0 (`STATE.md:3`, `00-front.tex:13`, `06-results.tex:3`) | 0 | Exact match |

### 2.3 Python Script Verification
Running `python3 scripts/deposit_contrast.py --report` reproduced every numerical planning value cited in V2 (`06-results.tex`, `05-methods.tex` Tables IV–V, `07-conclusions.tex` Tables VI–VII, `08-appendix.tex` Table XI). Arithmetic correctness does **not** validate the underlying statistical or physical assumptions documented below.

Note: `docs/bachelors-proposal/README.md:50–52` lists Windows-only `py -3.12` reproduction commands; cross-platform `python3` / venv paths are omitted.

---

## 3. Exact Line-by-Line Catalogue of V2 Defects

### 3.1 Blocker A — Invalid Unused-Insert / Unused-Corner Control (P0)
- **File & line:** `docs/bachelors-proposal/sections/05-methods.tex:12`
  > *"Unused inserts (or unused sibling corners) serve as matched clean chemical controls."*
- **Also echoed implicitly at:** `docs/bachelors-proposal/sections/00-front.tex:13` (*"comparing deposit-bearing edges with clean controls treated identically"*), `01-background.tex:14` (*"identically treated clean controls"*), `07-conclusions.tex:60` (Table VII `Track A: 24+12` mixes unused controls into DiD sizing).
- **Defect:** On an unused carbide corner, there is no wear land ($W = 0$ identically), no worn-to-unworn boundary $q_j$, and intact coating rather than exposed WC–Co substrate. Thus $q_j$, $W_0$, $W_1^*$, and $\Delta_1 = W_0 - W_1^*$ are undefined or degenerate, and chemical attack kinetics on intact PVD/CVD coating do not replicate acid attack (e.g., Co-binder leaching) on exposed worn WC–Co. Using unused corners as the primary $\bar{\Delta}_1^{\mathrm{clr}}$ arm in $\hat{\theta}_{\mathrm{DiD}} = \bar{\Delta}_1^{\mathrm{dep}} - \bar{\Delta}_1^{\mathrm{clr}}$ invalidates the causal contrast. (See `blocker_A_controls.md`.)
- **Secondary Track B gap:** `docs/bachelors-proposal/sections/05-methods.tex:13` defines Track B controls as *"retired corners from the same stream graded $\le 5\%$ visible zone-B deposit (sensitivity check at $0\%$)"*, with no justification for $5\%$, no sensitivity sweep at $2\%/10\%$, and **no exclusion criterion for a small deposit intersecting the lower wear-land boundary $q_j$** (where even $1\text{--}2\%$ coverage can shift $\mathrm{VB}_B$).

### 3.2 Blocker B — Title / Research Question / Objective Mismatch (P1)
- **Files & lines:**
  - `docs/bachelors-proposal/metadata.tex:3`: `\ProjectTitle{When Must a Turning Insert Be Cleaned Before Flank Wear Is Measured?}`
  - `docs/bachelors-proposal/sections/01-background.tex:14`: *"For one carbide grade turning one steel alloy family, how much does verified deposit removal shift fixed-station mean flank width ($\VB$) relative to identically treated clean controls, and can features of the uncleaned image predict when that shift exceeds $15\um$ or flips a $0.30\unit{mm}$ replacement decision?"*
  - `docs/bachelors-proposal/sections/01-background.tex:27`: Objective 2 bundles noise-adjusted spread with predictive rule fitting (`|Δ1| > 15 µm` or `0.30 mm` flips).
  - `docs/bachelors-proposal/sections/00-front.tex:13`: Abstract promises *"a held-out-insert rule linking uncleaned deposit area to cleaning necessity"* alongside the controlled shift estimate.
- **Defect:** The title asks a prescriptive, universal, decision-rule question (*"When Must..."*) implying validated shop-floor classification, whereas the primary powered design (Obj. 1) is a single-alloy controlled metrological estimation study with zero predictive sample-size justification. The compound RQ bundles four distinct questions (controlled bias estimation, measurement-system robustness/missingness, predictive cleaning necessity, and diagnostic/computational framing) under one confirmatory headline. (See `blocker_B_rq_title.md`.)

### 3.3 Blocker C — Naive Binary `15 µm` Label Rule Ignoring Measurement Error (P0)
- **Files & lines:**
  - `docs/bachelors-proposal/sections/01-background.tex:14` (*"predict when that shift exceeds $15\um$"*)
  - `docs/bachelors-proposal/sections/01-background.tex:27` (*"predicting $|\Delta_1| > 15\um$ (or $0.30\unit{mm}$ flips)"*)
  - `docs/bachelors-proposal/sections/05-methods.tex:55` (*"we predict $|\Delta_1| > 15\um$ and $0.30\unit{mm}$ flips via leave-one-insert-out cross-validation"*)
  - `docs/bachelors-proposal/README.md:17` (*"Predicts `|Δ1| > 15 µm` and `0.30 mm` flips..."*)
- **Defect:** Classifying raw observed $|\Delta_1^{\mathrm{obs}}| > 15\,\mu\mathrm{m}$ ignores measurement uncertainty! As V2 itself shows in Table V (`05-methods.tex:94–101`), under pure noise ($\theta = 0$) with $\sigma_{\Delta_1} = 10.2 / 15.0 / 20.0\,\mu\mathrm{m}$, **14.1% / 31.7% / 45.3%** of corners exceed $15\,\mu\mathrm{m}$. Training a classifier on noise-corrupted binary labels without a guard-band or uncertainty-aware 3-state scheme produces severely inflated false-positive label rates and uncalibrated predictions. *(Quantified in Wave 1 Track 2: `v3/uncertainty/label_uncertainty.py`.)*

### 3.4 Blocker D — Unsafe Default Decision Path (`else no-clean ok`) (P0)
- **File & line (CRITICAL):** `docs/bachelors-proposal/figures/workflow_tikz.tex:32`
  > `\node[outc,fill=green!6,draw=green!40!black] (o5) at (138,-15.5) {\textbf{Cleaning-rule output}\\Fit held-out deposit-area\\rule; else no-clean ok.};`
- **Additional unsafe / overclaiming paths:**
  - `workflow_tikz.tex:28–31` (`o3` green "Mean negligible ($\pm 15\um$)" and `o4` orange "Important mean shift / No $\Rightarrow$ inconclusive CI" both route into `o5`, so **an inconclusive CI can terminate in "else no-clean ok"**!).
  - `docs/bachelors-proposal/sections/05-methods.tex:55`: Binary shop rule *"clean when visible deposit exceeds $X\%$ of zone B (or touches $q_j$)"* implies the negation (*do not clean otherwise*) with no abstention, OOD, failure, or unreadable-state handling.
  - `docs/bachelors-proposal/sections/01-background.tex:10` and `00-front.tex:13`: Frame the project as solving *"when cleaning changes $\VB$ enough to matter"* without stating a conservative fallback if no rule is validated.
  - `docs/bachelors-proposal/README.md:17`: Repeats the binary predictive framing without abstention or conservative default.
- **Defect:** In industrial quality inspection, failing to clean an obscured insert when evidence is absent or inconclusive risks missing a worn/end-of-life tool ($\mathrm{VB}_B \ge 0.30\,\mathrm{mm}$), causing workpiece scrap, chatter, surface-integrity damage, tool fracture, or operator hazard. Green-box `else no-clean ok` inverts the fail-safe principle. (See `blocker_D_safe_rule.md` and `decision_flowchart_v3.mmd`.)

### 3.5 Blocker E — Single-Mean `24`-Corner `±4.00 µm` Sizing Bug & Table VI/VII Mismatch (P0)
- **File & line:** `docs/bachelors-proposal/sections/05-methods.tex:12`
  > *"As a scale check, 24 corners with $\sigma_{\Delta_1}=10\um$ yield a single-mean 95\% CI half-width of $\pm 4.00\um$ (ignoring clustering; per-speed subgroups are wider)."*
- **Verified in code:** `scripts/deposit_contrast.py:243–244` (`single_mean_half_width(10.0, 24)` = $1.96 \times 10 / \sqrt{24} = 4.0007 \to 4.00\,\mu\mathrm{m}$).
- **Defect:**
  1. **Wrong estimand:** The primary estimand (`01-background.tex:17`) is a **two-group contrast** $\hat{\theta}_{\mathrm{DiD}} = \bar{\Delta}_1^{\mathrm{dep}} - \bar{\Delta}_1^{\mathrm{clr}}$, not a single-group mean!
  2. **Wrong allocation & clustering:** `07-conclusions.tex:60` (Table VII) lists Track A as `24 + 12` (unbalanced 2:1, `k=2`, `W2=8`), which does **not** appear anywhere in Table VI (`07-conclusions.tex:38–51`, which only shows balanced `N/grp`). For $n_{\mathrm{dep}}=24, n_{\mathrm{clr}}=12, \sigma=10\,\mu\mathrm{m}$, even under independence ($\mathrm{ICC}=0$), the two-group normal 95% half-width is $1.96 \times 10 \sqrt{1/24 + 1/12} = 6.93\,\mu\mathrm{m}$ — **73% wider** than $\pm 4.00\,\mu\mathrm{m}$! Under $\mathrm{ICC}=0.30, m=3$ ($\mathrm{DEFF}=1.6$), it rises to $\approx 8.77\,\mu\mathrm{m}$ (and finite-$t$ makes it wider still).
  3. **Zero predictive-model sizing:** Neither `06-results.tex` nor `07-conclusions.tex` Table VI sizes the cohort required for fitting and independently validating the cleaning-rule classifier (e.g., Riley et al. 2020 `pmsampsize` criteria).
  4. **No attrition / treatment-failure / heteroscedasticity / finite-sample $t$ allowance:** Table VI relies exclusively on normal approximations with equal variance and 0% missingness/failure.
  *(Fully simulated in Wave 1 Track 1: `v3/stats/sample_size.py`.)*

### 3.6 Blocker F — Inverted 95% CI Pilot Control Gate (P0)
- **File & lines:**
  - `docs/bachelors-proposal/sections/06-results.tex:13`:
    > *"Instead, the pilot pauses before main collection only if: ... (2) the **entire 95% CI** for $\bar{\Delta}_1^{\mathrm{clr}}$ lies outside $[-5, +5]\um$ without identifiable cause;"*
  - `docs/bachelors-proposal/figures/workflow_tikz.tex:18` (Node `g1`):
    > *"Clear ctrl 95% CI / not wholly outside $\pm 5\um$?"*
  - `docs/bachelors-proposal/README.md:18`:
    > *"CI-based pilot control stop gates (avoiding 12.1%–29.2% false fails)"*
- **Defect:** Requiring the *entire* 95% CI to lie outside $[-5,+5]\,\mu\mathrm{m}$ before flagging a problem **inverts the burden of proof**! An underpowered/noisy pilot (e.g., $N_{\mathrm{clr}}=10$, $\sigma=15\,\mu\mathrm{m}$, 95% CI $[-1.3, +17.3]\,\mu\mathrm{m}$ around a **harmful $+8\,\mu\mathrm{m}$ etch shift**) passes the gate cleanly because the lower bound touches inside $[-5,+5]\,\mu\mathrm{m}$. Proper equivalence confirmation uses a **TOST 90% CI wholly inside $[-\delta_{\mathrm{eq}}, +\delta_{\mathrm{eq}}]$** with a 3-state outcome (equivalent / unacceptable / inconclusive). *(Simulated in Wave 1 Track 1: `v3/stats/control_gate.py`.)*

### 3.7 Blocker G — Unsubstantiated `±50 µm` Neighbour Envelope & Informative Missingness (P1)
- **File & lines:**
  - `docs/bachelors-proposal/sections/05-methods.tex:83`: Complete-map corner means (`11/11` stations) as primary input.
  - `docs/bachelors-proposal/sections/05-methods.tex:107`:
    > *"Instead, for any partial corner with readable stations, missing stations $j$ are bounded locally within the pre-specified neighbour envelope $\pm \Delta_{\mathrm{nbr}}$ (provisional $\pm 0.05\unit{mm}$ across adjacent stations, or the corner's own min/max readable station width). For example, 2 missing stations of 11 across 3\% of corners add only $\pm 0.27\um$ at $\Delta_{\mathrm{nbr}} = 0.05\unit{mm}$."*
  - Verified in code: `scripts/deposit_contrast.py:337` (`neighbor_span_mm: float = 0.05`) and `:491`.
- **Defect:** Heavy adhered deposits selectively hide the boundary at the exact stations where $\Delta_1$ is largest (**MNAR / informative missingness**). The $\pm 50\,\mu\mathrm{m}$ ($\pm 0.05\,\mathrm{mm}$) neighbour envelope has **no empirical turning-flank justification** cited in the text, yet it shrinks the reported bound impact 67-fold (from $\pm 18.0\,\mu\mathrm{m}$ to $\pm 0.27\,\mu\mathrm{m}$) and treats missing stations as smoothly bounded by adjacent readable stations — precisely what fails at localized protruding deposits, notches, or chipping. Moreover, `05-methods.tex:107` does not separate the 7 distinct measurement outcome states (fully measurable, partially obscured, completely unreadable, registration failure, incomplete removal, treatment damage, unresolved). *(Quantified in Wave 1 Track 2: `v3/uncertainty/missingness.py`.)*

### 3.8 Blocker H — Registration Residual vs. Gate Inconsistency & Incomplete GUM Budget (P1)
- **Files & lines:**
  - `docs/bachelors-proposal/sections/05-methods.tex:26`:
    > *"Any pair whose check-landmark residual exceeds $5\um$ (provisional) is flagged `datum-failed`."*
  - `docs/bachelors-proposal/sections/05-methods.tex:68` (Table IV) & `scripts/deposit_contrast.py:281,286`:
    > `Reg./datum resid. (B)`: $1.5 / \sqrt{3} = 0.866 \to 0.87\,\mu\mathrm{m}$
- **Defect:** If the acceptance gate permits check-landmark residuals up to **$5.0\,\mu\mathrm{m}$**, a worst-case rectangular residual bound of $\pm 5.0\,\mu\mathrm{m}$ implies standard uncertainty $5.0/\sqrt{3} = 2.89\,\mu\mathrm{m}$ (more than **3.3×** the assumed $0.87\,\mu\mathrm{m}$!). Either the gate must be tightened to $\le 1.5\,\mu\mathrm{m}$ or Table IV must adopt $5.0/\sqrt{3} = 2.89\,\mu\mathrm{m}$ (or an empirical pilot value).
- **Additional GUM omissions in Table IV (`05-methods.tex:59–77`):**
  1. Only residual scale drift ($0.5/\sqrt{3}\,\mu\mathrm{m}$) models covariance between $W_0$ and $W_1^*$; no explicit correlation matrix / `2 Cov(W0, W1*)` term is shown.
  2. Missing optical/metrology error terms: diffraction/NA optical resolution, magnification error, lens distortion, illumination variation, focus/DOF error, algorithmic/manual segmentation error, treatment-induced surface change, and missing-station effects.
  3. Table IV uses planning proxies only — clamped-sensor SD from Xiang 2026 (`12.5 µm`) and operator-mean range from Daicu 2022 (`8/2.534 = 3.16 µm`) — neither of which measures full insert unclamp/remount variance!
  4. `05-methods.tex:89` defines $0.30\,\mathrm{mm}$ "ambiguous" zone using paired-difference $U$, instead of single-state threshold uncertainty $u(W_{\text{single}})$! *(Resolved in Wave 1 Track 2: `v3/uncertainty/gum_budget.py`.)*

### 3.9 ExtraDrey Benchmark Discrepancy (`4 of 30` vs. `4 of 42`) (P1 — Factual/Reporting Error)
- **Location in V2:** `docs/bachelors-proposal/sections/02-literature.tex:45`
  > *"On the public ExtraDrey turning image release \citep{schibsdat2026extradrey}, our diagnostic check found 0 of 11 flank pairs passed a full silhouette-alignment rule and **4 of 30** missing-mate trials accepted a wrong frame---demonstrating why blind keys and explicit registration failure states are mandatory."*

#### Exact Reconciliation Against Repository Evidence
| Run ID | Directory / Report | Exact Repo Result | V2 Text (`02-literature.tex:45`) | Discrepancy? |
|---|---|---|---|---|
| **R17** | `experiments/morphology-and-wear-label/runs/2026-12-12-01-optical-coverage/REPORT.md` | 11/11 CT017 end keys had both 100×/150× views & heightmap names; 0 matching masks | Not cited explicitly | Minor omission |
| **R18** | `experiments/morphology-and-wear-label/runs/2026-12-12-02-flank-alignment/REPORT.md` | **0 of 11** pairs passed the full silhouette-alignment rule (11/11 passed printed bar/scale check; medians: count 10/13, errors 13.66 px at 55 & 5.71 px at 90) | *"0 of 11 flank pairs passed a full silhouette-alignment rule"* | **Exact match** (note: single CT017 edge only) |
| **R19** | `experiments/morphology-and-wear-label/runs/2026-12-12-03-datum-transfer/REPORT.md` | **0 of 11** endpoints supported both registration routes (`H0→Ht`: 0/11; `L0→Lt`: 1/11; `H0→H30`: 1/1; `Ht→Lt`: 11/11; `H(t-30)→Lt`: 11/11) | Not cited explicitly | Omitted (strengthens datum motivation) |
| **R20** | `experiments/morphology-and-wear-label/runs/2026-12-12-04-pairing/REPORT.md` | 7/7 (CT018_1) + 16/16 (CT019_1) = 23/23 correct known-present filename-time matches; 69/69 links | Not cited explicitly | Minor omission |
| **R21** | `experiments/morphology-and-wear-label/runs/2026-12-12-05-missing-mate/REPORT.md` & `result.json` | **4 of 42** texture false selections (**0/12** CT018_1 + **4/30** CT019_1; 38 abstentions; 3 distinct CT019 targets: 210 s/+60 s, 510 s/−60 s, 510 s/+60 s, 570 s/−60 s) **AND 1 of 42** geometry false selections (CT019 570 s/−60 s) | **"4 of 30 missing-mate trials accepted a wrong frame"** | **YES — Denominator mismatch!** V2 quoted only the CT019_1 subset denominator (`30`), dropping CT018_1's `12` zero-error triplets and omitting the `1/42` geometry false selection and `3` unique target count. |

**Required fix:** Revise `02-literature.tex:45` to state *"0 of 11 CT017 flank pairs passed a full silhouette-alignment rule (and 0 of 11 supported complete datum transfer), while 4 of 42 missing-mate triplets (0 of 12 on CT018_1; 4 of 30 on CT019_1 across 3 targets, plus 1 of 42 by geometry alone) accepted a wrong −30 s frame."*

### 3.10 Literature, Standards, and Metadata Gaps (P1/P2)
1. **HTTP 403 / Abstract-only turning papers (2):**
   - `bushlya2024ageing` (`02-literature.tex:26`, `knowledge/cards/bushlya2024ageing.md`): Fig. 6b pre/post-etch magnitude is `UNKNOWN / TO-VERIFY-IN-LIBRARY` (ScienceDirect OA PDF returned HTTP 403).
   - `bertolini2023uvat` (`02-literature.tex:39`, `knowledge/cards/bertolini2023uvat.md`): Etching-method text is `UNKNOWN / TO-VERIFY-IN-LIBRARY` (Padua OA PDF returned HTTP 403).
2. **Unread copyrighted standard (1):**
   - `iso3685_1993` (`02-literature.tex:35`, `knowledge/CLAIMS.md` C220): Catalogue metadata only; §8.3 and Annex G (exact zone-B definition, notch/crater exclusions, cleaning clauses) remain unread.
3. **Preview-only milling standard (1):**
   - `iso8688_2_1989` (`02-literature.tex:35`, `knowledge/CLAIMS.md` C221): Public iTeh preview / clause 7.5 summary only; end milling only.
4. **Foundational statistical/metrology works cited at abstract/metadata level (5):**
   - `jcgm100_2008` (C222), `bland1986agreement` (C223), `lakens2017equivalence` (C224), `shrout1979intraclass` (C225), `burdick2003msa` (C226) are all marked `VERIFIED-ABSTRACT` in `knowledge/CLAIMS.md`. For formal equations (e.g., TOST, GUM Type A/B, ICC, MLS/REML intervals), cite exact sections from accessible full texts (note: JCGM 100:2008 is freely downloadable from BIPM, and Lakens 2017 is OA!).
5. **Missing systematic database search:** `02-literature.tex:15` — no dated Scopus or Web of Science search has been executed yet.
6. **Untriaged optical/adhesion `maybe` items (6):** `ahmed2019structures`, `jurkovic2005ccd`, `holst2022pipeline`, `thakre2019vision`, `ercetin2024processing`, `mian2019sampling` remain `maybe` in `knowledge/SOURCES.md` (`STATE.md:15`).
7. **Literature-search / citation caveats from `peer-review-S-A3.md` & `ref-check.md`:**
   - `zhao2020specific` returns HTTP 404 (uncited in V2, still in `refs/library.bib`).
   - `insperger2007delay` has 2006 online / 2007 issue mismatch (uncited in V2).
   - `ref-check.md` notes 4 expected non-DOI mismatches (`latifzada2013estimation`, `hoier2019transfer`, `iso3685_1993`, `iso8688_2_1989`) + 1 missing Crossref author field (`jcgm100_2008`).
   - Verify whether `Shabani 2017` (`10.3390/coatings7100165`, noted in `peer-review-S-A3.md:62`) should be added to the comparison matrix Table II.
   - Verify `02-literature.tex` citations include exact process tags and don't overstate milling analogies.
8. **Blank submission metadata:** `docs/bachelors-proposal/metadata.tex:5–7` leaves `\StudentNames`, `\Institution`, and `\SupervisorName` empty.

### 3.11 Missing Physical & Operational Resources (External Blockers)
All physical items in `docs/bachelors-proposal/sections/05-methods.tex:34–50` (Table III) and `07-conclusions.tex:69–77` (Table VIII) remain unsecured / `TBD`:
- Track A lathe time, traceable steel bar stock, single ISO carbide insert grade/coating, coolant spec; **or** Track B named shop supplier + ≥20 intake photos.
- Microscope model, objective NA, camera `px/mm`, illumination, stage micrometer serial ID, kinematic seating fixture CAD & clamp torque.
- Approved chemical reagent (conc., temp., time, rinse/dry), SDS posted, fume hood, PPE, neutralisation/waste protocol, EHS & supervisor sign-off.
- 3D optical profilometer and SEM/EDS instrument slots and technician bookings.
- 3 trained readers + 2 non-reader deposit graders with written anonymisation consent.
- Cost quotes (all 6 rows of Table VIII are `TBD`).
- Practical allowance $\delta$ confirmed by supervisor (currently provisional $\delta = 15\,\mu\mathrm{m}$).
- Venue/human brief decision (`Machines` special issue deadline 31 March 2027 noted in `STATE.md:23`; desktop token usage UNKNOWN).
