Skills invoked: `paper-lookup` (K-Dense; OpenAlex/arXiv/Semantic Scholar/OpenCitations/Crossref/DataCite endpoints and its hazards guidance), `citation-management` (Crossref/DataCite DOI verification), `scientific-critical-thinking` (appraisal of answers (a)–(c)). The repo's `.agents/skills/lit-search/SKILL.md` conventions were also read and followed (query log, dedupe against SOURCES and already-screened, honest counts). No repo ledger was edited.

# Lane C · Physics-informed, hybrid and cross-condition flank-wear models (turning)

**Date:** 25 December 2026. **Status:** exploratory search round (not a formal systematic review count). **Agent:** literature-search subagent, lane C.
**Scope:** turning first. Milling and drilling items are kept only as labelled methodological evidence. Main window 2018–2026. Older records appear only where they are direct prior art for questions (a)–(c).
**Dedupe:** checked against `already-screened.txt` (195 lines) and by grep of `SOURCES.md`, `CLAIMS.md` and `search-log.md`. Already-screened papers (Abeni ×2, Albertelli 2022, Pálmai, Jemielniak, Ståhl, Pashmforoush 2024, Pusma Jurado, Stemmer, He, Schibsdat, Nguyen) are **not** re-reported as new records. They are cited only as evidence in §3.

---

## 1. Query log

Access date for all calls: 2026-12-25. Generic UA `btp-lit-agent/1.0`. No key, no personal data sent. "Count" is the index's total. "Shown" is the number of ranked records inspected.

### 1a. OpenAlex `/works?search=` (filter `publication_year:2018-2026` unless noted)

| # | Exact query | Count | Shown |
|---|---|---:|---:|
| Q01 | `physics-informed neural network flank wear turning` | 322 | 25 |
| Q02 | `Bayesian Taylor tool life turning updating` | 4310 | 15 |
| Q03 | `Usui wear model parameter identification turning flank wear` | 102 | 15 |
| Q04 | `Takeyama Murata wear rate model turning calibration` | 17 | 15 |
| Q05 | `particle filter tool wear prediction turning` | 5928 | 15 |
| Q06 | `Kalman filter flank wear estimation turning` | 160 | 15 |
| Q07 | `transfer learning tool wear turning different cutting conditions` | 12988 | 20 |
| Q08 | `domain adaptation tool wear prediction turning` | 10516 | 15 |
| Q09 | `remaining useful life cutting tool turning insert` | 12898 | 20 |
| Q10 | `intermittent optical inspections flank wear observer Archard feed force turning` (2025–2026) | 1 | 1 |
| Q10b | `Nouioua flank wear turning` (no year filter) | 116 | 15 |
| Q11 | `tool wear variable cutting speed cumulative turning prediction` | 2119 | 20 |
| Q12 | `tool life varying cutting conditions damage accumulation linear rule turning` | 4114 | 15 |
| Q13 | `Archard wear model flank wear turning calibration experiment` | 41 | 15 |
| Q14 | `Wiener process gamma process tool wear degradation turning` | 110 | 15 |
| Q15 | `Bayesian calibration wear rate model uncertainty cutting tool` | 2479 | 15 |
| Q16 | `Gaussian process regression flank wear turning uncertainty` | 325 | 15 |
| Q17 | `tool wear prediction unseen cutting conditions extrapolation turning hybrid model` | 197 | 15 |
| Q18 | `Colding tool life equation wear` | 26350 | 15 |
| Q19 | `Miner rule tool life variable cutting speed` (no year filter) | 4946 | 15 (all off-topic: mining, fatigue) |
| Q20 | `tool wear history dependence cutting speed change sequence flank wear rate` (no year filter) | 542 | 15 |
| Q21 | `stochastic tool life model varying machining conditions cumulative` | — | failed, HTTP 429 |

After Q21 the OpenAlex anonymous daily budget was exhausted (`X-RateLimit-Remaining-USD: 0`, `Retry-After: 16409` s). Single-DOI lookups (free) kept working and supplied abstracts. **Warning:** list and filter queries after this point could not be run. One cited-by chase (Karandikar 2013 IJPHM, W3136990436) failed for this reason.

### 1b. Other indexes

| Source | Exact query | Result |
|---|---|---|
| arXiv API | `all:"tool wear" AND all:turning` (sorted by date) | 7 total. None new in scope |
| arXiv API | `all:"flank wear"` | 4 total. Already known or off-scope |
| arXiv API | `all:"tool wear" AND (all:Kalman OR all:"particle filter" OR all:"physics-informed")` | 2 total. Off-scope |
| Semantic Scholar `/paper/search` | 3 queries (`flank wear Kalman filter sparse measurements turning`; `tool wear cumulative damage variable cutting speed turning`; `Bayesian tool life Taylor equation turning uncertainty`) | All HTTP 429 without key. **No S2 results.** An `S2_API_KEY` would help |
| Web search | `Nouioua state-increment observer intermittent optical inspections flank wear turning Archard feed force` | Manuscript **not found**. Surfaced the Park & Ulsoy 1993 adaptive observer and Danai & Ulsoy |
| Web search | `"Optimisation-based identification and covariance tuning of a linear Kalman filter for flank wear estimation" Inconel 718` | Manuscript **not found**. Surfaced the Niaki/Mears Kalman papers |
| Web search | `turning tool wear variable cutting speed "linear damage" OR "Miner" cumulative tool life experimental validation sequence high-low low-high` | Abeni records (repository blocked, HTTP 403), Albertelli 2022 |
| Web search | `Bayesian inference Taylor tool life parameters turning posterior predictive held-out cutting speed inserts` | Karandikar/Schmitz series (author copies on mtrc.utk.edu) |
| Web search | `Usui wear model coefficients Bayesian calibration uncertainty quantification turning flank wear prediction new cutting speed` | Hosseinkhani thesis lead. Nothing combining all four elements |
| Web search | `tool flank wear Kalman filter intermittent microscope measurements cutting force between inspections turning uncertainty interval coverage` | No coverage study found |
| Web search | `Bernini Malguzzi Albertelli Monno "particle filter" flank wear turning ...` | Polimi copy found but blocked (HTTP 403) |
| Web search | `"mechanism-informed hybrid analytical and data-driven framework ..." turning Usui` | Paper text not found. Led to Pashmforoush 2025 (milling) and Heydarlou 2026 (milling) |
| Web search | `turning flank wear prediction transfer learning "unseen cutting speed" OR "new cutting conditions" leave-one-condition-out inserts 2024 2025 2026` | No turning leave-one-speed-out transfer study found |
| Crossref `query.bibliographic` | 12 title lookups (Park & Ulsoy, Niaki ×2, Karandikar ×4, Memarianpour, Moliner-Heredia, Wei, Hosseinkhani, Zawada-Tomkiewicz, Wang CASE) | One correct top hit per lookup |

### 1c. Citation chasing

Counts are index matches. OpenAlex `filter=cites:W…`, sorted by `cited_by_count:desc`.

| Seed | ID | Direction | Matches | New leads kept |
|---|---|---|---:|---|
| Abeni 2025 Wear | W4403528205 | cited-by | 13 | Wei 2026 (JMP), Liu 2026 review, Zawada-Tomkiewicz 2026, Li 2026 review (Measurement), Hu/Zhuang/Ding 2026 (lead only) |
| Abeni 2025 Procedia | W4409170143 | cited-by | 5 | Zawada-Tomkiewicz 2025 |
| Ståhl 2014 (no DOI) | W1739458653 | cited-by | 5 | Laakso & Johansson 2019, Johansson 2019 thesis (lead), Khadka 2025 review (lead) |
| Albertelli 2022 | W3201404864 | cited-by | 15 | none new in scope |
| Pálmai 2014 | W1972288557 | cited-by | 7 | none new in scope |
| Bernini 2024 | W4391127907 | cited-by | 22 | Rong 2024 (process UNKNOWN, lead) |
| Park & Ulsoy 1993 Pt 1 / Pt 2 | W2055964195 / W2019830548 | cited-by, 2018+ | 4 / 9 | Sadhukhan 2021 |
| Niaki 2016 | W2461218363 | cited-by, 2018+ | 73 | Zhang, Katinas & Shin 2018. Yang 2024 EKF RUL (milling, PHM 2010) |
| Sadhukhan 2021 | W3121936231 | cited-by, 2018+ | 16 | none new |
| Karandikar 2014 Pt 2 | W2016943890 | cited-by, 2018+ | 53 | Gao 2021, Wang 2023 CASE, Memarianpour 2021 |
| Karandikar 2013 IJPHM | W3136990436 | cited-by | failed (429) | — |
| Pashmforoush 2024 | 10.1016/j.jmsy.2024.09.008 | cited-by via **OpenCitations** index v2 | 27 citing DOIs, titles resolved on Crossref | Pashmforoush 2025 (milling). Others are off-scope or milling |

---

## 2. New records

Access legend: **FULLTEXT** means the full text was read (source given). **ABSTRACT** means the abstract was read. **DESCRIPTION** means a repository record description was read (no article exists or none was found). **METADATA** means title and bibliographic data only, with no finding claimed.

Every DOI below was resolved on Crossref (journal and proceedings items) or DataCite (Zenodo, IEEE DataPort) on 2026-12-25, and title, first author and year were matched. Discrepancies are noted. Process tags follow AGENTS rule 6.

| citekey | Title | Year | Venue | DOI | Process | Access | Verified finding (what I actually read) | Relevance |
|---|---|---|---|---|---|---|---|---|
| nouioua2026observer | Code and derived data: physics-based state-increment observer fusing intermittent optical measurements with cutting-force signals for flank-wear estimation in turning | 2026 | Zenodo (software + derived data), v2.0.0, 10 Dec 2026 | 10.5281/zenodo.24281659 (concept); v2 10.5281/zenodo.25063203 | turning | DESCRIPTION (Zenodo API record) | The estimator anchors absolute wear on the **latest optical inspection** and adds the increment since that inspection. The increment comes from the **feed force** through an observer whose structure follows a worn-tool force model and **Archard's law**. Comparators: a **Kalman filter re-initialised at each inspection** and GPR. Protocols: chronological, **leave-one-edge-out** and life-blocked, at **four inspection cadences**. Statistics use a unique-pass moving-block bootstrap. v2 removes the charge-amplifier offset for "all three trajectories". Raw data are available on request. Whether **calibrated predictive intervals** are reported: UNKNOWN. Associated manuscript: **not located**. Creator lists differ between OpenAlex (includes "Chaaben Arroussi") and the Zenodo v2 API ("Chekalil, Swaminathan"). | **Critical** for (b) |
| leonardi2026kalman | MATLAB code and experimental data for flank wear estimation in Inconel 718 turning | 2026 | Zenodo, 20 Sep 2026 | 10.5281/zenodo.22864794 (concept); 10.5281/zenodo.22864795 | turning | DESCRIPTION | Four replicate dry turning tests of IN718, coated carbide, Vc 45 m/min, f 0.05 mm/rev, ap 0.5 mm, successive 9 mm passes. Analyses: **wear-model parameter identification**, Kalman covariance tuning, static-regression baselines, cross-validation, per-insert assessment, force-threshold estimation. Accompanies the manuscript "Optimisation-based identification and covariance tuning of a linear Kalman filter for flank wear estimation from cutting force…" (not located). Only **one cutting condition**. | High for (a)/(b) |
| parkulsoy1993theory | On-Line Flank Wear Estimation Using an Adaptive Observer and Computer Vision, Part 1: Theory | 1993 | J. Eng. Ind. 115:30–36 | 10.1115/1.2901635 | turning | ABSTRACT | Flank wear is modelled as the sum of two unmeasurable states. Inputs are f, Vc and ap. The output is cutting force. An adaptive observer (observer + RLS) is **intermittently calibrated using direct flank-wear measurements via computer vision**. | **Critical prior art** for (b) |
| parkulsoy1993experiment | On-Line Flank Wear Estimation Using an Adaptive Observer and Computer Vision, Part 2: Experiment | 1993 | J. Eng. Ind. 115:37–43 | 10.1115/1.2901636 | turning | ABSTRACT | Turning experiments under **constant and time-varying cutting conditions**. Model parameters come from preliminary experiments or literature. Conditions were chosen to satisfy observer assumptions ("typical of finishing"). The authors report "very accurate" estimation. No numbers in the abstract. No interval reporting. | **Critical prior art** for (b) |
| niaki2016ekf | State of health monitoring in machining: Extended Kalman filter for tool wear assessment in turning of IN718 hard-to-machine alloy | 2016 | J. Manuf. Processes 24:361–369 | 10.1016/j.jmapro.2016.06.015 | turning | ABSTRACT (Clemson repository page, paraphrase) | EKF tracks flank-wear **area** in wet turning of IN718 under **variable feed**. Spindle power is the measurement. The wear model is a third-order polynomial. State uncertainty falls until about 200–250 µm, then rises. Wear uncertainty uses a bathtub-shaped failure pdf. The authors report up to 60% better accuracy than a deterministic method. Interval **calibration**: UNKNOWN. | High for (b) |
| niaki2015kalman | In-process Tool Flank Wear Estimation in Machining Gamma-prime Strengthened Alloys Using Kalman Filter | 2015 | Procedia Manuf. 1:696–707 | 10.1016/j.promfg.2015.09.018 | UNKNOWN ("machining") | ABSTRACT | A Kalman filter with spindle-power input predicts flank wear. Maximum estimation error 18%. | Medium |
| sadhukhan2021ukf | Tool condition monitoring: unscented Kalman filter for tool flank wear estimation in turning of Inconel 718 | 2021 | Mach. Sci. Technol. 25:331–348 | 10.1080/10910344.2020.1855650 | turning | ABSTRACT | Discrete flank-wear model with **abrasion and diffusion** components as states. Cutting force is the output. UKF beats EKF in simulation and in hardware experiments. No sparse-inspection or interval-coverage information in the abstract. | High for (b) |
| bernini2024hybrid | Hybrid prognostics to estimate cutting inserts remaining useful life based on direct wear observation | 2024 | MSSP 210 | 10.1016/j.ymssp.2024.111163 | UNKNOWN in the abstract ("cutting inserts"). Turning is likely but unverified | ABSTRACT (CC-BY full text exists, but the publisher and Polimi copies returned HTTP 403) | A **particle filter** adapts MLP weights or cubic-polynomial (P3) coefficients to **recurrent direct VB observations**. It outputs RUL with a pdf. Trained on **one** run-to-failure and validated on **four** run-to-failures "in different cutting conditions". It "adapt[s] to wear trends … obtained with cutting parameters not previously tested". Future work: add physical features such as specific force coefficients. Whether sensor data are used between inspections, and coverage: UNKNOWN. | **Critical** for (a)/(b) |
| karandikar2014bayes | Tool life prediction using Bayesian updating. Part 2: Turning tool life using a Markov Chain Monte Carlo approach | 2014 | Precis. Eng. 38:18–27 | 10.1016/j.precisioneng.2013.06.007 | turning | **FULLTEXT** (author copy, mtrc.utk.edu) | Extended Taylor law V^p f^q T = C. Uniform priors p U(2,6), q U(1,5), C U(1e6,1e8) (§4.1). Metropolis–Hastings sampling (§4.3). Updated on **3 single tests**: 153.6/0.51 → 22.47 min, 192.01/0.61 → 6.52, 230.42/0.51 → 5.58 (Table 1; FWW limit 0.4 mm; KC9110 coated carbide, forged AISI 4137, Okuma LC-40). Predicted **two new (V, f) combinations with two new tests each**: 192.01/0.51 measured 11.46 and 10.33 min, Bayes (10.5, 0.73). 230.42/0.61 measured 2.23 and 2.55 min, Bayes (3.3, 0.37) (Table 2). **Both prediction speeds also appear in the update set** with a different feed. No coverage statistic. The abstract says "MS309 steel", while §4.1 says forged AISI 4137: an internal discrepancy. | **Critical prior art** for (a) |
| karandikar2013rul | Remaining useful tool life predictions in turning using Bayesian inference | 2013 (vol 4(2). Crossref `issued` = 2020; PDF footer "2012 025") | Int. J. PHM 4 | 10.36001/ijphm.2013.v4i2.2122 | turning | **FULLTEXT** (CC BY 3.0, PHM Society) | Spindle-power RMS increment growth curves (2nd-order) serve as random sample paths, reweighted by Bayes' rule. FWW was read after **every pass** with a 60× in-machine microscope. Limit 0.5 mm (§2.1). Training tests: 153.6/0.51, 192.01/0.61, 230.42/0.51 (m/min, mm/rev). The new combination 192.01/0.51 had a tool-life prior **N(21, 2) passes by linear interpolation**. The two new tests lasted **16 and 17 passes** (§4). The 95% RUL at end of life was −1.6 and −3.7 passes (Figs 18, 22). Future work: improve the prior with data from later tests (§4). Setup dimensions match the 2014 paper (174.6 mm diameter, ap about 4.1 mm), so **probably the same experiments** (inference). | High for (a)/(b) |
| wang2023cognitive | A New Prediction Method of Tool Life Considering Cognitive Uncertainty by Delayed Rejection Adaptive Sampling | 2023 | IEEE CASE 2023 | 10.1109/case56687.2023.10260669 | turning | ABSTRACT | Bayesian updating of extended-Taylor constants (DRAM-MCMC). Priors come from expert knowledge and historical data. Verified on "turning tests of cemented carbide tools and MS309 steel". **Probable reuse of the Karandikar data** (inference). Held-out design: UNKNOWN. | Medium for (a) |
| gao2021approximate | Turning tool life reliability analysis based on approximate Bayesian theory | 2021 | Proc. IMechE O | 10.1177/1748006x211043753 | turning | ABSTRACT | Taylor-based reliability model with parameters updated by **approximate Bayesian computation**. Monte Carlo reliability. "Validated against experimental samples of turning tool wear". Data source and held-out conditions: UNKNOWN. | Medium for (a) |
| memarianpour2021initial | Study of the Effects of Initial Cutting Conditions and Transition Period on Ultimate Tool Life when Machining Inconel 718 | 2021 | Materials 14:592 | 10.3390/ma14030592 | turning | **FULLTEXT** (MDPI HTML, Tables 2–3 re-fetched verbatim) | Dry turning of IN718 with Seco CNMG TS2500 CVD inserts. Reference condition 45 m/min, 0.25 mm/rev, ap 1 mm. **Only the first 4 s** differ: 25 or 65 m/min, or 0.15 or 0.35 mm/rev (Table 2). New edge per test, two repeats averaged, VBmax from SEM. Table 3 VBmax at 46 s: 0.4412 (ref), 0.3393 (25 m/min start), 0.6373 (65 m/min start) mm. Section 3.1 gives life to 300 µm of 33.9 s vs 17.4 s (low vs high initial speed). No Miner or additivity test is stated. The authors appeal to "chaos theory" for initial-condition sensitivity. | **High** for (c) |
| memarianpour2020initial | Initial tool wear behavior in high-speed turning of Inconel 718 | 2020 (OpenAlex 2019) | Trans. CSME 44:395–404 | 10.1139/tcsme-2019-0110 | turning | ABSTRACT | Initial-wear mechanism (adhesion) depends on Vc and f. The steady-state period is short at higher Vc and f. | Low–medium for (c) |
| zhang2018robust | Robust Tool Wear Monitoring Using Systematic Feature Selection in Turning Processes With Consideration of Uncertainties | 2018 | J. Manuf. Sci. Eng. 140 | 10.1115/1.4040267 | turning | ABSTRACT | Feature normalisation removes the dependence on cutting conditions, tool and material. A type-2 fuzzy basis-function network outputs **uncertainty bounds**. Trained on 4140 and predicted **Inconel 718 turning** with RMSE 7.80 µm. Bound **coverage** is not given in the abstract. | Medium (cross-material transfer with UQ) |
| wang2021pf | Research on Fusion Monitoring Method of Turning Cutting Tool Wear Based on Particle Filter Algorithm | 2021 | IEEE Access 9:85903–85917 | 10.1109/access.2021.3086667 | turning | ABSTRACT (IEEE PDF blocked, HTTP 418) | A particle filter fuses an **FE wear model** with sensor data for AISI 1045 and 4340 turning. MAPE is 0.6–4.1% lower than either source alone. Wear law, split and intervals: UNKNOWN. | Medium for (b) |
| zhuang2021digital | Digital Twin-Driven Tool Wear Monitoring and Predicting Method for the Turning Process | 2021 | Symmetry 13:1438 | 10.3390/sym13081438 | turning | FULLTEXT (MDPI HTML; first 100 k of 104 k characters) | The wear rate sums Takeyama–Murata abrasive, Usui adhesive and diffusive terms (§4.1, Eqs 11–14). Constants were "calculated using the virtual model", with no experimental calibration or uncertainty. One condition only: IN718, 120 m/min, 0.1 mm/rev, 0.5 mm (Table 5). Updating is threshold-based. **No quantitative validation** in the text read. | Medium (negative example) |
| moliner2021scarce | Model-based tool condition prognosis using power consumption and scarce surface roughness measurements | 2021 | J. Manuf. Syst. 61:311–325 | 10.1016/j.jmsy.2021.09.001 | UNKNOWN | ABSTRACT | Continuous power plus **periodic (scarce) roughness measurements**. Polynomial models updated by adaptive RLS. Strategies validated on a dataset "generated using theoretical models". The target is roughness, not VB. | Medium (sparse-measurement analogue) |
| laakso2019logit | There is logic in logit – including wear rate in Colding's tool wear model | 2019 (vol 38, 2019 conference) | Procedia Manuf. 38:1066–1073 | 10.1016/j.promfg.2020.01.194 | UNKNOWN (speed and feed model) | ABSTRACT | A logit-function wear-**rate** term added to the Taylor and Colding models predicts VB(t) at any Vc and f. Fit about 10%. Uncertainty and held-out tests: UNKNOWN. Cites Ståhl 2014. | Medium for (a) |
| tavares2026integration | Integration of physics-based models and machine learning approaches for tool wear prediction in machining | 2026 | J. Manuf. Processes 174:646–668 | 10.1016/j.jmapro.2026.07.068 | review (turning + milling) | ABSTRACT | 122 WoS studies from 2020–2025. P0–P5 taxonomy. Median error reduction 44.3% over auditable baselines (51 studies). Within-dataset partitioning 59.0%. **Explicit OOD testing 31.1%**. **No cross-machine validation**. No drift detection in the online subset. | High (gap evidence) |
| liu2026crosscondition | A systematic review of cross-condition tool wear monitoring technologies oriented toward industrial applications | 2027 (Crossref issue; online 2026) | MSSP 264 | 10.1016/j.ymssp.2026.115385 | review | METADATA | No abstract available. Cites Abeni 2025. Obtain before use. | Medium |
| kumarg2026review | Toward Intelligent Prognostics of Cutting Tools in Machining: A Review of RUL Prediction Using Digital Twins, Deep Learning, and Transfer Learning, with Emphasis on Turning | 2026 | Machines | 10.3390/machines0004740728 (unusual form, but resolves on Crossref) | review (turning focus) | ABSTRACT | PRISMA-ScR scoping review, 154 records, search to Nov 2026. Covers transfer learning and domain generalisation across machine, condition and material. Identifies hybrid physics + fusion + transfer as promising. | Medium |
| schwarz2026wavelet | Machine learning-based tool wear prediction in turning using decorrelated wavelet features | 2026 | IJAMT | 10.1007/s00170-026-19660-8 | turning | ABSTRACT | Piezo sensors printed on the holder. The target is projected flank-wear **area in pixels**. Tool-wise holdout (8 and 36 tools). Authors: results "concern generalization to unseen cutting edges, not to unseen cutting conditions". | Medium (stated gap) |
| zawada2026stochastic | A unified micro–macro stochastic framework for tool wear evolution and lifetime prediction | 2027 (Crossref vol 227; online 2026) | Tribol. Int. 227:112738 | 10.1016/j.triboint.2026.112738 | UNKNOWN | ABSTRACT | Contact-scale degradation reduced to a state-dependent **SDE with jumps** for flank wear. Tool life is posed as a **first-passage** problem. Parameters are identified from reconstructed wear increments. Cites Abeni 2025. | Medium for (a)/(c) |
| wei2026mechanism | A mechanism-informed hybrid analytical and data-driven framework for physically consistent tool wear rate prediction | 2026 | J. Manuf. Processes 173:886–906 | 10.1016/j.jmapro.2026.07.007 | UNKNOWN | METADATA (no abstract in OpenAlex or Crossref) | Wear-**rate** framework that cites Abeni 2025. Content UNKNOWN. **Obtain**: possible direct competitor for (a). | High (unread) |
| kodacsy2026analytical | Analytical Prediction of Cutting Tool Wear by Analysis of Wear Models | 2026 | Hung. J. Ind. Chem. 54:77–85 | 10.33927/hjic-2026-20 | turning | ABSTRACT | Compares linear, power, exponential and cubic VB–t forms for a closed-form tool-life criterion. "Single measured wear curve … rather than full statistical validation". | Low |
| wang2023wiener | Cutting tool wear prediction based on the multi-stage Wiener process | 2023 | IJAMT 129:5319–5333 | 10.1007/s00170-023-12648-8 | UNKNOWN | ABSTRACT | Three-stage Wiener degradation, EM fitting, Monte Carlo reliability on flank-wear data. | Low–medium |
| zawada2025predictive | Developing a Predictive Wear Model for Intelligent Tool Change Systems | 2025 | Acta Mech. Autom. 19:398–405 | 10.2478/ama-2025-0047 | UNKNOWN (edge reduction measured in process) | ABSTRACT | First-order inertial adaptive model, self-tuning from in-process geometric measurements. Beats an adaptive linear model (NRMSE). Cites Abeni 2025. | Low–medium for (b) |
| ponce2026drilling | Tool wear estimation in drilling of Inconel 718 via Bayesian state-space modeling | 2026 | J. Manuf. Processes 173 | 10.1016/j.jmapro.2026.06.050 | **drilling** (methodological only) | ABSTRACT | Wear is a latent monotone state with spindle current as the signal. **Hierarchical models for tool-to-tool variability**. Bayesian inference handles **missing direct wear measurements**. Leave-one-out plus a test on **unseen cutting conditions**. HDI(95%) about ±10 µm. | **High** (method template for (a)+(b), not turning) |
| pashmforoush2025milling | Tool wear prediction in milling process using physics-informed machine learning and thermo-mechanical force model with monitoring applications | 2025 | J. Manuf. Syst. 82:1192–1212 | 10.1016/j.jmsy.2025.08.014 | **milling** | ABSTRACT (Sabancı repository, paraphrased) | Milling extension of the 2024 turning PIML. Over 16% gain versus ML alone. Inverse model trained on simulated forces. | Low–medium (milling) |
| chen2026pinn | A method for predicting tool remaining useful life based on a physics-informed neural network | 2026 | Sci. Rep. | 10.1038/s41598-026-72453-7 | **milling** (PHM 2010) | ABSTRACT | Archard-derived wear rate used as a loss constraint for an LSTM. MAE 4.25 µm on PHM 2010. | Low (milling) |
| hosseinkhani2018calibration | A hybrid experimental and simulation approach to evaluate the calibration of tool wear rate models in machining | 2018 | IJAMT 96:2709–2724 | 10.1007/s00170-018-1687-5 | orthogonal cutting (per web snippet of the related thesis) | METADATA | No finding claimed. Lead for calibration of Usui-type rate laws. | Low–medium |

**Metadata-only leads, not counted:** Gao, Hu & Xu 2021, *Condition monitoring and life prediction of the turning tool based on ELM and transfer learning*, Neural Comput. Appl. 34:3399–3410, 10.1007/s00521-021-05716-1 (turning, no abstract). Zaretalab et al. 2020, *Machining condition-based stochastic modeling of cutting tool's life*, IJAMT 111:3159–3173, 10.1007/s00170-020-06225-6. Nouioua 2026, *Telecentric Flank Wear Image Dataset for CNC Turning Inserts…*, IEEE DataPort, 10.21227/qrtk-hj33 (DataCite verified; turning VB image dataset, possibly the optical source for nouioua2026observer: UNKNOWN). Several cited-by hits for milling, such as Ma 2023 MSSP 10.1016/j.ymssp.2023.110599 and Wang 2025 RESS 10.1016/j.ress.2025.111984, were not screened past metadata.

**Count:** 32 new records in the table. 3 are FULLTEXT (Karandikar 2014, Karandikar 2013, Memarianpour 2021) and 1 is partial FULLTEXT (Zhuang 2021). Two are DESCRIPTION-level Zenodo records. 4 are milling or drilling, labelled.

---

## 3. Direct answers (adversarial, `scientific-critical-thinking` applied)

### (a) A wear-rate law with explicit parameter uncertainty, validated at a held-out cutting speed in turning with independent inserts?

**Answer: partially yes, before 2018, for a tool-life endpoint law. No such study was found for a wear-rate (VB-trajectory) law at a genuinely new speed level.**

- **Strongest precedent: karandikar2014bayes (FULLTEXT).** It gives a posterior distribution over extended-Taylor constants and predicts tool life for **two (V, f) combinations not in the update set**, with **two independent inserts each** (Table 2). Three limits stop this from settling (a):
  1. The prediction speeds (192.01 and 230.42 m/min) **also appear in the update set** with a different feed. This is a held-out *combination*, not a held-out *speed*.
  2. The quantity is time to FWW = 0.4 mm, not a wear-rate trajectory.
  3. No coverage is reported.
- My arithmetic from Table 2 (**inference**) assumes the second number is the predictive SD, as the paper's notation implies. On that reading, at 230.42/0.61 both measured lives (2.23 and 2.55 min) lie about 2.9 and 2.0 SD below the Bayes mean of 3.3 min. Two of four held-out tests would then fall outside a nominal 95% band. The paper's Section 7 itself notes that spread depends on an assumed 10% likelihood SD.
- **karandikar2013rul (FULLTEXT)** shows the same pattern. Its linearly interpolated prior for the new combination was N(21, 2) passes, but the measured lives were 16 and 17 passes, i.e. 2.0–2.5 SD early (**inference**). Both papers probably use one experimental campaign (**inference** from identical setup dimensions), and wang2023cognitive appears to reuse the MS309 data. Independent replication is therefore thin.
- **bernini2024hybrid (ABSTRACT)** says its particle filter adapts to wear trends "obtained with cutting parameters not previously tested" after training on **one** run-to-failure. Whether a whole speed was held out, and whether RUL intervals were calibrated, is UNKNOWN until the full text is read.
- **ponce2026drilling (drilling)** already does hierarchical Bayesian latent-wear modelling with tests on unseen cutting conditions. **The method is not new; only its application to turning with a held-out speed would be.**
- Already-screened comparators also fall short:
  - Stemmer 2025 holds out a **feed**, not a speed, and its uncertainty is UNKNOWN.
  - Pusma Jurado 2026 reports 90–95% empirical coverage with leave-one-tool-out (C164), but within its factorial speed levels.
  - The Abeni curves are fitted per speed with spread bounds and no held-out speed.
  - leonardi2026kalman identifies wear-model parameters at **one** speed.
  - zhuang2021digital uses Usui and Takeyama–Murata with **uncalibrated** constants and **no validation**.
- **Unread risks:** wei2026mechanism (wear-rate, cites Abeni) and gao2021approximate.

**Defensible claim, if the project wants one:** "In the records screened, no turning study fits a *wear-rate* law with posterior parameter uncertainty and checks *coverage* of VB-trajectory predictions at a cutting speed level absent from calibration, using independent inserts." **The novelty must not be phrased as "Bayesian tool life in turning". Karandikar et al. 2014 pre-empts that.**

### (b) Sparse optical VB inspections combined with a sensor-driven state-space model, with calibrated intervals between inspections?

**Answer: the combination is not novel. Calibrated intervals are not shown in any record I could read, but the closest 2026 record may contain them.**

- **parkulsoy1993theory and parkulsoy1993experiment (ABSTRACT)** describe the exact architecture: a force-driven adaptive observer **intermittently calibrated by computer-vision flank-wear measurements**, tested in turning under constant and time-varying conditions. No intervals.
- Later filters provide state covariance but report no calibration: niaki2016ekf (EKF, spindle power, wear-dependent uncertainty), sadhukhan2021ukf (UKF, force) and leonardi2026kalman (linear KF with optimised covariances).
- **nouioua2026observer (DESCRIPTION) is the most dangerous record.** It is a December 2026 turning study with:
  - wear anchored on the latest inspection, plus force- and Archard-based increments;
  - a **KF re-initialised at each inspection** as a comparator;
  - leave-one-edge-out and life-blocked protocols;
  - **four inspection cadences**;
  - bootstrap statistics.
  The description does not say whether predictive intervals between inspections were **calibrated** (coverage). The manuscript was not found in OpenAlex or web search, so it may be under review. Treat (b) as **at high risk of being pre-empted** until it is read.
- Other near misses:
  - bernini2024hybrid gives RUL pdfs from direct observations. Sensor use between inspections is UNKNOWN.
  - Pusma Jurado 2026 (already screened) gives coverage-checked bands from sparse inspections, but with no sensor state-space model.
  - ponce2026drilling handles missing direct measurements in a Bayesian state-space model, but in drilling, and its coverage is UNKNOWN.
  - moliner2021scarce uses a scarce-measurement design with roughness, not VB.

### (c) Has anyone tested whether wear accumulation under speed changes follows the linear (Miner-like) rule in turning?

**Answer: yes, partially and with mixed conclusions. A matched-exposure, replicated reversal test for VB was not found.**

- **Departures reported:**
  - Jemielniak 1985 (already screened, C146) reports that speed **sequence** strongly affected crater depth rate on coated carbide.
  - Pálmai 2014 (already screened) proposes a **non-linear** cumulative-damage model for changing speeds. Its abstract level is recorded in the repo.
  - **memarianpour2021initial (FULLTEXT, new)** shows that changing **only the first 4 s** shifts later wear and life strongly: VBmax at 46 s was 0.339 vs 0.441 vs 0.637 mm for 25, 45 and 65 m/min starts (Table 3).
- **My inference from Table 3:** between 4 and 8 s, under *identical* reference conditions, VBmax grew 0.105 mm (reference start), 0.009 mm (25 m/min start) and 0.051 mm (65 m/min start). The 65 m/min start had the *largest* VB at 4 s but a smaller increment than the reference. This is hard to reconcile with any VB-state-only rate law, linear-additive or not. The caveats are large: two repeats averaged, SEM VBmax, IN718 with BUE as the primary mode, and inconsistencies between text and percentages noted on reading. **Low certainty.**
- **Near-linear behaviour reported:** Abeni Procedia 2025 (already screened, C122/C138) describes "small nonlinear effects", but its reversed schedules have **unequal exposure** at the middle speed and no matched terminal inspection. Albertelli 2022 (already screened, abstract) predicted SSV tool life within 6% using a generalised model. Whether that model is a Miner-type integral is UNKNOWN: the Springer full text returned HTTP 503 this session.
- **Not found:** a turning experiment in which AB and BA schedules give each speed **equal time**, use replicated independent inserts, end at a **common inspection**, and **test additivity formally**. That remains the narrow open gap. It matches the repo's earlier conclusion (C138).

---

## 4. Authors' stated gaps (from text actually read)

- **tavares2026integration:** explicit OOD testing in 31.1% of studies; within-dataset partitioning 59.0%; **cross-machine validation absent**; drift detection absent online; "architectural maturity has outpaced reporting maturity".
- **schwarz2026wavelet:** results cover unseen edges, "not … unseen cutting conditions".
- **karandikar2013rul §4:** future work will improve the prior using data from subsequent tests and compare Bayesian updating methods. **karandikar2014bayes §7:** posterior spread depends on the assumed likelihood uncertainty.
- **bernini2024hybrid:** physical features such as specific force coefficients could be integrated with direct wear measurements.
- **memarianpour2021initial §§3–4:** proposed mechanisms (friction, heat, micro-structural deflection) are unconfirmed and need morphology, vibration and heat monitoring during the transition period. Only dry cutting, one ap and one grade were tested.
- **zhuang2021digital §§5.2.1, 6:** 2D orthogonal simplification. Nose runout and ambient temperature were not modelled. Full-life-cycle coverage is needed.
- **ponce2026drilling:** tool-to-tool variability is "usually neglected". Experiments are limited to few samples and conditions.
- **kodacsy2026analytical:** a single wear curve, not full statistical validation.
- **parkulsoy1993experiment:** cutting conditions were restricted to satisfy observer assumptions (finishing).

---

## 5. Inferred open gaps (**INFERENCE**, not author statements)

1. **Held-out-speed wear-rate UQ (turning).** Posterior-predictive VB(t) at a speed level absent from calibration, with independent inserts and coverage reported. Karandikar 2014 covers endpoint tool life at held-out (V, f) combinations only. Its own Table 2 suggests possible under-coverage, which would be worth replicating.
2. **Calibrated inter-inspection intervals versus inspection cadence.** This is open only if nouioua2026observer does not report coverage. **Blocker: obtain that manuscript or README.** The Zenodo zip was not downloaded, because downloads need explicit approval.
3. **Hierarchical (tool-to-tool) Bayesian state-space model for turning**, as in Ponce-Vanegas 2026 for drilling, with the drift given by a speed-dependent wear-rate law and a held-out speed.
4. **Matched-exposure AB vs BA speed reversal for VB** with replicated inserts and a formal additivity test. Memarianpour's initial-condition sensitivity suggests that order or early history can matter even for short blocks.
5. **Independent replication of Bayesian Taylor updating in turning.** The 2013, 2014 and 2023 records probably share one dataset.

## 6. Open items and next steps

- **Obtain** the manuscripts behind nouioua2026observer and leonardi2026kalman: contact the authors, or approve a Zenodo README or zip download.
- **Obtain** full texts of wei2026mechanism, bernini2024hybrid (CC-BY, but the copies were bot-blocked; the team may need to download it manually), Albertelli 2022 (Springer OA returned 503) and liu2026crosscondition.
- Re-run the OpenAlex cited-by chase on Karandikar 2013 (W3136990436) and Bernini 2024 forward links after the quota resets, or with an `OPENALEX_API_KEY`. Semantic Scholar needs an `S2_API_KEY`.
- The integrator should copy rows into `SOURCES.md`. Proposed claims: Karandikar 2014 Table 2 values (FULLTEXT); Memarianpour Table 3 (FULLTEXT); Park & Ulsoy intermittent vision calibration (ABSTRACT); Nouioua 2026 protocol description (DESCRIPTION; not an article claim).

> UNCERTAIN: The process for bernini2024hybrid, niaki2015kalman, moliner2021scarce, laakso2019logit, zawada2026stochastic, wang2023wiener and wei2026mechanism is not stated in what I read. Do not cite any of them as turning evidence until the process is verified.
