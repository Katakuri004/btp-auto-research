# Wave 1 Track 1 Report: Statistical Design Verification (`v3/stats/`)

Covers **Blocker F / E01** (control acceptance gate), **Blocker E / E02** (controlled-contrast DiD sample size, workload decomposition, and Riley 2020 predictive-model sizing), and **E11** (practical tolerance sensitivity across δ ∈ {5, 10, 15, 20, 30} µm). All calculations use synthetic/analytical models — no physical turning inserts have been measured.

## 1. Experiment Manifest & Reproducibility

| Field | E01 (`control_gate.py`) | E02 (`sample_size.py`) | E11 (`tolerance_sensitivity.py`) |
|---|---|---|---|
| Baseline repo tag | `proposal-2026-12-27` (`0f1c25c`) | `proposal-2026-12-27` (`0f1c25c`) | `proposal-2026-12-27` (`0f1c25c`) |
| Run `HEAD` commit | `af05fd3` (strictly `v3/stats/` writes) | `af05fd3` (strictly `v3/stats/` writes) | `ed138e6` (strictly `v3/stats/` writes) |
| Seed | `20261227` | `20261228` | Deterministic quadrature (no MC) |
| MC draws per cell | `10,000` | `8,000` | Exact 1D `scipy.integrate.quad` |
| Runtime | `35.60 s` | `1.84 s` | `72.44 s` |
| Environment | Python `3.12.16`, NumPy `2.5.5`, SciPy `1.18.1`, Matplotlib `3.11.2`, pytest `9.2.0` | same | same |
| JSON output | [e01_control_gate.json](results/e01_control_gate.json) | [e02_sample_size.json](results/e02_sample_size.json) | [e11_tolerance_sensitivity.json](results/e11_tolerance_sensitivity.json) |

Note: the two sibling tracks committed `ed138e6` (Track 2, `v3/uncertainty/`) and `af05fd3` (Track 3, `v3/design/`) during execution; no file outside `v3/stats/` was modified by Track 1. Exact JSON manifests retain the exact SHA recorded by each run.

### Reproduction Commands

```bash
cd /Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/stats
PY=../../.venv/bin/python
$PY control_gate.py
$PY sample_size.py
$PY tolerance_sensitivity.py
$PY -m pytest -v test_stats.py
```

Test suite result: **12 passed in 3.94 s** ([test_stats.py](test_stats.py)).

---

## 2. Blocker F / E01 — Inverted Control Gate vs 3-State TOST Equivalence Gate

### 2.1 Analytical Proof of V2 Gate Inversion

V2 (`05-methods.tex`, `06-results.tex`) paused the pilot only when the **entire 95% CI** for the control mean shift lay outside `[-5, +5] µm`:
$$\text{V2 accepts iff } |\bar{x}| \le \delta_{\text{eq}} + t_{\text{df}, 0.975}\frac{s}{\sqrt{n}}.$$
Because noise increases the acceptance threshold unboundedly, $P_{\text{accept}}(\theta) \to 1$ for *any* finite harmful shift $\theta$ as $\text{SE} \to \infty$, and $P_{\text{accept}}(\pm\delta_{\text{eq}}) > 0.50$ for all $\text{SE} > 0$. By contrast, the 3-state TOST equivalence gate (90% CI vs $[-\delta_{\text{eq}}, +\delta_{\text{eq}}]$, $\alpha = 0.05$ per side) requires $|\bar{x}| \le \delta_{\text{eq}} - t_{\text{df}, 0.95}\,s/\sqrt{n}$:

- **Equivalent (PASS):** $[L_{90}, U_{90}] \subseteq [-\delta_{\text{eq}}, +\delta_{\text{eq}}]$
- **Unacceptable (FAIL):** $L_{90} > +\delta_{\text{eq}}$ or $U_{90} < -\delta_{\text{eq}}$
- **Inconclusive (PAUSE):** otherwise (straddles boundary or underpowered)

### 2.2 Selected Exact Analytical & MC Operating Characteristics ($\delta_{\text{eq}} = \pm 5\ \mu\text{m}$)

Max discrepancy across the full core MC-vs-analytical grid (10,000 draws/cell): V2 accept **`0.00949`**, TOST equivalent **`0.00879`**.

| $n_{\text{clr}}$ | SD (µm) | Expected 95% HW (µm) | V2 Accept @ 5 µm | V2 Accept @ 10 µm | V2 Accept @ 15 µm | TOST PASS @ 0 µm | TOST PASS @ 5 µm | TOST FAIL @ 10 µm | TOST Inc. @ 0 µm | Naive Fail @ 0 µm |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 10.2 | 7.30 | 0.9750 | 0.7166 | 0.2124 | 0.0580 | 0.0187 | 0.4161 | 0.9400 | 0.1211 |
| 10 | 15.0 | 10.73 | 0.9749 | 0.8449 | 0.5308 | 0.0036 | 0.0021 | 0.2517 | 0.9878 | 0.2918 |
| 10 | 20.0 | 14.31 | 0.9747 | 0.8944 | 0.7072 | 0.0003 | 0.0002 | 0.1808 | 0.9824 | 0.4292 |
| 20 | 15.0 | 7.02 | 0.9750 | 0.7068 | 0.1927 | 0.0262 | 0.0089 | 0.4179 | 0.9718 | 0.1360 |
| 6 | 15.0 | 15.74 | 0.9746 | 0.9011 | 0.7353 | 0.0028 | 0.0020 | 0.1750 | 0.9791 | 0.4142 |

**Critical finding:** V2's `n_clr = 10` pilot accepts a **10 µm harmful control shift** (2× the ±5 µm limit, 67% of the 15 µm practical tolerance) **71.7%–89.4%** of the time, and even a **15 µm harmful shift** **21.2%–70.7%** of the time. TOST holds boundary Type I error strictly $\le 0.05$ and routes underpowered pilots (`94.0%–98.8%` inconclusive at $\theta = 0$) to pause/re-size rather than falsely claiming clean controls.

### 2.3 Clustering & Stress Robustness ($n_{\text{clr}} = 30$, SD $= 10\ \mu\text{m}$, $m = 3$, $\delta_{\text{eq}} = \pm 5\ \mu\text{m}$)

- **Clustering error inflation at $\theta = +5\ \mu\text{m}$:** Ignoring within-insert ICC inflates TOST boundary Type I error from `0.0502` (ICC=0.00) to **`0.0719`** (ICC=0.15), **`0.0961`** (ICC=0.30; 95% CI coverage drops to `87.9%`), and **`0.1230`** (ICC=0.50; coverage `83.0%`). Insert-level Student-t restores nominal Type I control (`0.0479`, `0.0508`, `0.0432`, `0.0359`) and 95% coverage (`95.0%–95.4%`).
- **Distributional / outlier / missingness stress (independent, $n_{\text{clr}} = 30$, SD $= 10\ \mu\text{m}$):**
  - Baseline normal: TOST power @ 0 µm `0.6898`, Type I @ 5 µm `0.0514`, coverage `0.9504`.
  - Unequal variance (4:1 ratio): power `0.6980`, Type I `0.0498`.
  - Heavy tails ($t_{\text{df}=4}$): power `0.7247`, Type I `0.0466`.
  - **Skewed ($\text{Gamma}(k=1.5)$):** inflates boundary Type I error to **`0.0901`** (coverage `0.9343`).
  - **Symmetric outliers ($\pm 3.5\sigma$):** slash power from `0.6898` to **`0.3859`** (5%) and **`0.1956`** (10%).
  - **Asymmetric outliers ($+3.5\sigma$, 5%):** slash power to **`0.3543`** and cut coverage to `0.9136` (boundary Type I drops to `0.0131` because outliers shift $\bar{x}$ upward past +5 µm).
  - **MCAR missingness:** preserves Type I (`0.0494` at 10%, `0.0511` at 20%) but erodes power to `0.6205` (10%) and `0.5309` (20%).

### 2.4 Minimum Control Corners $n_{\text{clr}}$ for 80% TOST Power ($\theta = 0$, $m = 3$)

| Control margin $\delta_{\text{eq}}$ | % of 15 µm $\delta$ | SD = 5 µm (ICC 0 / 0.3) | SD = 10 µm (ICC 0 / 0.3) | SD = 15 µm (ICC 0 / 0.3) | SD = 20 µm (ICC 0 / 0.3) |
|---:|---:|---:|---:|---:|---:|
| ±5.0 µm | 33.3% | 11 / 19 | 36 / 60 | 79 / 128 | 139 / 224 |
| ±7.5 µm | 50.0% | 6 / 11 | 17 / 29 | 36 / 60 | 64 / 105 |
| ±10.0 µm | 66.7% | 4 / 9 | 11 / 19 | 21 / 36 | 36 / 60 |

*(Full grid including df and exact SE is in [e01_control_gate.json](results/e01_control_gate.json).)*

Figures:
- [e01_v2_vs_tost_oc.png](figures/e01_v2_vs_tost_oc.png) ([SVG](figures/e01_v2_vs_tost_oc.svg))
- [e01_tost_margins_nclr.png](figures/e01_tost_margins_nclr.png) ([SVG](figures/e01_tost_margins_nclr.svg))
- [e01_stress_robustness.png](figures/e01_stress_robustness.png) ([SVG](figures/e01_stress_robustness.svg))

---

## 3. Blocker E / E02 — DiD Sample Size, Workload Decomposition & Predictive Model Sizing

### 3.1 Verification of V2's ±4.00 µm Bug vs Reviewer Calculation (24 dep + 12 clr, SD $= 10\ \mu\text{m}$)

| Metric | Value (µm) | Factor vs V2 | Explanation |
|---|---:|---:|---|
| **V2 claimed** (`05-methods.tex:12`) | **±4.0008** | 1.00× | Single-mean formula $z_{0.975}\cdot 10/\sqrt{24}$ (omits control arm, ICC, finite df) |
| Reviewer independent DiD (normal) | **±6.9295** | 1.732× | $\text{SE}=10\sqrt{1/24+1/12}=3.5355\ \mu\text{m}$ ($\sqrt{3}\times$ wider) |
| Reviewer independent DiD (Welch t) | ±7.3302 | 1.832× | Corner-level Satterthwaite df |
| **Reviewer clustered DiD (DEFF=1.6, normal)** | **±8.7652** | **2.191×** | $\text{SE}=4.4721\ \mu\text{m}$ ($m=3, \text{ICC}=0.30$) |
| Clustered DiD (pooled insert t, df=10) | ±9.9645 | 2.491× | 8 dep + 4 clr inserts, equal variance |
| **Clustered DiD (Welch insert t, df=6.1)** | **±10.9010** | **2.725×** | Unequal insert counts (`df_dep=7, df_clr=3`) |

*(Also reproduced `06-results.tex:7`: $N=45$/grp, SD $= 15\ \mu\text{m}$, $m=3$, ICC $= 0.30$ $\to$ SE $= 4.00\ \mu\text{m}$, normal 95% HW $= 7.84\ \mu\text{m}$.)*

### 3.2 Monte Carlo Verification of Clustered DiD Inference (8,000 sims/cell)

| Design | Analyt. SE (µm) | MC emp. SD (µm) | Analyt. HW95 (µm) | MC mean HW95 (µm) | Cov95 Insert Welch | Cov95 CR1 | Cov95 Naive Corner |
|---|---:|---:|---:|---:|---:|---:|---:|
| 54+36, SD=15/10, ICC=0.3 | 3.333 | 3.327 | 6.828 | 6.799 | **0.9539** | 0.9527 | **0.8791** |
| 54+36, SD=15/10, ICC=0.3, var $m$ | 3.428 | 3.368 | 7.022 | 6.831 | **0.9497** | 0.9450 | **0.8759** |
| 120+120, SD=15/15, ICC=0.3 | 2.449 | 2.444 | 4.877 | 4.857 | **0.9513** | 0.9511 | **0.8800** |

*Variable cluster sizes ($\text{CV}_m = 0.35$, Eldridge et al. 2006) inflate DEFF at $m=3$, ICC $=0.30$ from `1.600` to `1.710`, raising required total corners (`HW ≤ 7.5 µm`, SD=15/10, $r=1.5$) from `78` to `83`. Repeat-remount sensitivity at $\sigma_{\text{bio}} = 10\ \mu\text{m}$, $\sigma_{\text{rem}} = 10\ \mu\text{m}$: dropping from $k=3$ to $k=2$ raises composite pair SD `13.25 → 14.46 µm` and required corners/group from `43` to `50` (`HW ≤ 7.5 µm`). Attrition buffer at 10% / 20% / 30% raises primary recruited total from `78` (47+31) to `88` / `98` / `113` corners.*

### 3.3 Non-Zero Effect TOST Power (54+36, SD $= 15/10\ \mu\text{m}$, ICC $= 0.30$, SE $= 3.33\ \mu\text{m}$, df $= 28.0$)

- At $\delta_{\text{eq}} = \pm 15\ \mu\text{m}$: power = **`0.9939`** ($\theta=0$), **`0.9841`** ($\theta=2$), **`0.9000`** ($\theta=5$).
- At $\delta_{\text{eq}} = \pm 10\ \mu\text{m}$: power = **`0.8000`** ($\theta=0$), **`0.7259`** ($\theta=2$), **`0.4251`** ($\theta=5$).
- At $\delta_{\text{eq}} = \pm 7.5\ \mu\text{m}$: power = `0.4184` ($\theta=0$), `0.3584` ($\theta=2$), `0.1587` ($\theta=5$).
- At $\delta_{\text{eq}} = \pm 5\ \mu\text{m}$: power = `0.0197` ($\theta=0$), `0.0165` ($\theta=2$), `0.0065` ($\theta=5$).

### 3.4 Provisional Pilot & Main-Study Design Table

| Option | Inserts (dep / clr / unused) | Analyzable corners (dep / clr / unused) | Attrition % → Recruit | Assumed SD (dep/clr, µm) | SE (µm) | 95% HW normal / insert-t (µm) | TOST ±15 pwr ($\theta=0$ / $5$) | Captures / Read. / Clicks (analyz.) | Clicks w/ attr. |
|---|---|---|---|---|---:|---:|---:|---:|---:|
| **Pilot (MSA & feasibility)** | 4 / 4 / 2 | 10 / 10 / 4 | 15% → 12/12/5 | 15 / 10 | 7.21 | 14.13 / 19.90 | 0.235 / 0.195 | 156 / 468 / 5,940 | 7,095 |
| **Lean Track A** | 12 / 8 / 2 | 36 / 24 / 6 | 20% → 45/30/8 | 12 / 8 | 3.27 | 6.40 / 6.86 | 0.994 / 0.903 | 280 / 840 / 11,418 | 14,223 |
| **Primary Recommended Main** | **18 / 12 / 3** | **54 / 36 / 8** | **20% → 68/45/10** | **15 / 10** | **3.33** | **6.53 / 6.83** | **0.994 / 0.900** | **416 / 1,248 / 16,962** | **21,087** |
| **High-Precision Main** | 40 / 40 / 4 | 120 / 120 / 10 | 20% → 150/150/13 | 15 / 15 | 2.45 | 4.80 / 4.88 | 1.000 / 0.992 | 1,032 / 3,096 / 42,306 | 52,701 |

*All rows assume $m=3$ corners/insert, ICC $=0.30$, 3 readers, 11 stations, mark-once registration, $k=3$ (pilot) or $k=2$ (main), and $W_2$ stability subset (4 / 8 / 12 / 16 corners). Cost drivers escalate from ~10 inserts & 1-day lathe trial (Pilot) to 33–42 inserts, 2–3 lathe shifts, and 16 SEM/3D checks (Primary), vs multi-semester 84–105 inserts (High-Precision).*

### 3.5 Equal-n Workload Decomposition (Separating Protocol vs Sample-Size Savings)

V2's headline **`5.62×`** click reduction (`87,912 → 15,642`) conflates two distinct effects:
1. **Sample-size reduction (`111+111 → 45+45`, old protocol):** **`2.47×`** (`87,912 → 35,640`) — bought by sacrificing 95% HW from ±5.0 µm to ±7.84 µm.
2. **Protocol / measurement-efficiency savings at equal $n$:** **`1.71×`** from mark-once registration alone (`87,912 → 51,282`), **`1.50×`** from $k=3 \to 2$ (`87,912 → 58,608`), **`2.40×`** combined (`87,912 → 36,630`), and **`2.35×`** adding $W_2=12$ (`37,422`). At $n=45+45$, `35,640 / 15,642 = 2.28×` (`2.467 × 2.278 = 5.620×`).

### 3.6 Predictive Cleaning Model Sizing (Riley et al. 2020 `pmsampsize` vs 10 EPV)

Implemented exact 3-criteria binary-outcome Riley et al. (2020) *BMJ* 368:m441 sizing using Gauss-Hermite quadrature for exact Cox-Snell $R^2_{\text{CS}}$ from anticipated C-statistic (validated on textbook hand-check: `p=10, φ=0.05, R²_CS=0.08 → n1=1075, n2=581, n3=73`).

| $p$ | Prev. $\phi$ | $C$-stat | $R^2_{\text{CS}}$ | Crit. 1 (S≥0.90) | Crit. 2 (ΔNag≤0.05) | Crit. 3 (±0.05 prev.) | **Riley Indep.** | **Riley DEFF=1.6** | Naive 10 EPV |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 0.25 | 0.80 | 0.2102 | 113 | 78 | 289 | **289** | **463** | 120 |
| 3 | 0.35 | 0.75 | 0.1734 | 141 | 74 | 350 | **350** | **560** | 86 |
| 3 | 0.35 | 0.80 | 0.2458 | 95 | 71 | 350 | **350** | **560** | 86 |
| 3 | 0.35 | 0.85 | 0.3295 | 66 | 67 | 350 | **350** | **560** | 86 |
| 5 | 0.35 | 0.80 | 0.2458 | 157 | 118 | 350 | **350** | **560** | 143 |
| 8 | 0.35 | 0.75 | 0.1734 | 374 | 197 | 350 | **374** | **599** | 229 |

**Independent validation (exact Clopper-Pearson):** Targeting 95% sensitivity at $\phi=0.35$ requires **`127` events / `363` indep. (`581` clustered)** validation corners for lower CI $\ge 90\%$, or **`46` events / `132` indep. (`212` clustered)** for lower CI $\ge 85\%$.

**Verdict:** The proposed physical BTP cohort (24–90 deposit corners, clustered) **cannot power a confirmatory predictive cleaning model** — Criterion 3 alone demands 350 independent (560 clustered) corners, and even Criterion 1 shrinkage demands 66–234 independent (106–375 clustered) corners for $p=3\text{–}5$. The cleaning rule **must remain strictly exploratory**.

Figures:
- [e02_halfwidth_vs_n.png](figures/e02_halfwidth_vs_n.png) ([SVG](figures/e02_halfwidth_vs_n.svg))
- [e02_riley_vs_epv.png](figures/e02_riley_vs_epv.png) ([SVG](figures/e02_riley_vs_epv.svg))
- [e02_workload_decomposition.png](figures/e02_workload_decomposition.png) ([SVG](figures/e02_workload_decomposition.svg))

---

## 4. E11 — Tolerance Sensitivity ($\delta \in \{5, 10, 15, 20, 30\}\ \mu\text{m}$)

*(Latent shift priors are illustrative planning distributions, not observed insert data. Track 2's gate-consistent correlated GUM budget gives $U = 11.939\ \mu\text{m}$ — even stricter than V2's $10.13\ \mu\text{m}$ baseline shown below.)*

| $\delta$ (µm) | % of 0.30 mm | Max $U$ (TUR=3 / TUR=2) | TUR @ $U=10.13$ (V2) / $11.94$ (v3) | $n$/grp HW ≤ $\delta/2$ | $n$/grp TOST 80% ($\theta=0$ / $\delta/4$) | $n_{\text{clr}}$ ($\delta/3$, SD=10) | Prev. bimodal | Guard-band indet. ($\sigma=5$ / $10.2$) | 0.30 mm ambig. zone (`N(270,60²)`) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **5** | 1.7% | 1.7 / 2.5 | 0.49 / 0.42 | 447 | 249 / 324 | 498 | 48.2% | 75.1% / 86.5% | 5.9% |
| **10** | 3.3% | 3.3 / 5.0 | 0.99 / 0.84 | 115 | 64 / 83 | 128 | 29.7% | 82.3% / 91.8% | 11.7% |
| **15** | 5.0% | 5.0 / 7.5 | 1.48 / 1.26 | 53 | 30 / 38 | 60 | 24.3% | 49.7% / 95.4% | 17.5% |
| **20** | 6.7% | 6.7 / 10.0 | 1.97 / 1.68 | 32 | 18 / 23 | 36 | 18.0% | 30.5% / 97.6% | 23.1% |
| **30** | 10.0% | 10.0 / 15.0 | 2.96 / 2.51 | 17 | 10 / 12 | 19 | 4.8% | 16.9% / 51.9% | 34.1% |

*(Sample sizes at SD $= 15\ \mu\text{m}$, $m=3$, ICC $= 0.30$ unless noted. Guard-band uses $k=2$, bimodal prior.)*

Notice the sharp practical trade-off:
- At **$\delta = 5\text{–}10\ \mu\text{m}$**, optical metrology fails (`TUR ≤ 1.0`), `gbTol = 0.000` (impossible to certify within-tolerance), and required $N$ explodes (`115–447`/grp).
- At **$\delta = 15\ \mu\text{m}$** (5% of 0.30 mm), sample size is practical (`53`/grp for `HW ≤ 7.5 µm`, `30`/grp for 80% TOST @ 0), **only** if optical noise is tightly controlled (`σ = 5 µm` keeps indeterminate rate at `49.7%`, whereas `σ = 10.2 µm` drives it to **`95.4%`** with `gbTol = 0.000`).
- At **$\delta = 20\text{–}30\ \mu\text{m}$**, optical `TUR` reaches `1.7–2.5` (v3) / `2.0–3.0` (V2) with modest sample sizes (`17–32`/grp), at the cost of allowing a wider ambiguous zone near 0.30 mm (`23.1%–34.1%`).

Figure: [e11_tolerance_dashboard.png](figures/e11_tolerance_dashboard.png) ([SVG](figures/e11_tolerance_dashboard.svg))

---

## 5. Limitations & Concrete Recommendations

### Limitations
1. All planning SDs, ICCs, latent shift distributions, and wear distributions are **hypothetical**; physical variance components must be measured in the feasibility pilot before locking main-study $N$.
2. Parametric TOST assumes approximate normality of insert-level means; skewness ($\text{Gamma } k=1.5$) inflates boundary Type I error to `0.090`.
3. Equal-cluster DEFF ignores informative cluster-size variation (e.g., heavily worn inserts yielding fewer readable corners — see Track 2 MNAR report).
4. E11's `U = 10.13 µm` reference used V2's budget; cross-checking against Track 2's gate-consistent `U = 11.94 µm` confirms every feasibility conclusion moves in the more conservative direction.

### Recommendations
1. **Replace V2's control gate immediately (Blocker F):** Adopt the 3-state TOST equivalence gate on **insert-level** means (90% CI wholly inside $[-\delta_{\text{eq}}, +\delta_{\text{eq}}]$), paired with a trimmed-mean or cluster-bootstrap sensitivity check for skewness/outliers. Use $\delta_{\text{eq}} = \pm 5\ \mu\text{m}$ only if pilot SD $\le 8\text{–}10\ \mu\text{m}$ and $n_{\text{clr}} \ge 36\text{–}60$; otherwise explicitly pre-specify $\pm 7.5\ \mu\text{m}$ (consuming 50% of $\delta = 15\ \mu\text{m}$) or treat control equivalence as inconclusive.
2. **Adopt the revised DiD design table (Blocker E):** Retire the erroneous ±4.00 µm single-mean claim. Size the main campaign for **54 deposit + 36 worn control + 8 unused damage control corners** (18/12/3 inserts, recruited to **68/45/10** for 20% attrition), delivering insert-level Welch 95% HW `±6.83 µm` at SD $=15/10\ \mu\text{m}$, ICC $=0.30$. Report equal-$n$ workload savings (`2.28×–2.40×`) separately from sample-size savings (`2.47×`).
3. **Demote any predictive cleaning model to strictly exploratory:** Cite Riley et al. (2020) rather than 10 EPV; acknowledge that a physical BTP cohort of 24–90 corners cannot power model development (`350–560` corners) or high-sensitivity validation (`132–581` corners).
4. **Report E11 sensitivity across $\delta \in \{10, 15, 20, 30\}\ \mu\text{m}$:** Keep $\delta = 15\ \mu\text{m}$ strictly provisional and contingent on pilot-measured `U` and `σ_rem`.
