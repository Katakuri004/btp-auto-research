# Adversarial novelty, feasibility and significance attack on candidate S-B

**Candidate (from `candidates-v2.md` §S-B).** Fit tool-life or tool-wear laws (Taylor, extended Taylor, Colding, Usui-rate) on two cutting speeds of a published turning study. Predict the third speed's tool life or VB(t), and check it against the stated uncertainty interval. Summarise coverage across many studies. Test whether failures cluster where the authors report a change of wear mechanism. Data are digitised from published figures and tables.

**Date:** 25 December 2026. **Agent:** adversarial reviewer subagent (S-B). **Status:** exploratory, bounded search. This is not a systematic review count.

**Skills used:**
- `paper-lookup` (K-Dense): endpoint selection, Europe PMC full-text retrieval, the "HTTP 200 is not success" checks.
- `citation-management` (K-Dense): Crossref DOI verification of every record listed below.
- `statistical-power` (K-Dense): exact binomial and Monte Carlo power. Its bundled `power.py` was used as a cross-check.
- `scientific-critical-thinking` (K-Dense): the verdict structure (identification, unit of analysis, dependence, multiplicity).

**Access limits.** OpenAlex daily budget and Semantic Scholar were unavailable, as stated in the brief, so no cited-by chases were run. Crossref returned intermittent HTTP 429; every failed call was retried, and all DOIs below finally returned `OK`. WebSearch results are summaries produced by the search tool. Every claim marked FULLTEXT below was checked against text extracted locally from the PDF (`pdftotext`). Generic UA `btp-lit-agent/1.0`; no personal data was sent.

**Dedupe.** Checked against `already-screened.txt` and `lit-C-physics-models.md`. Already-known records (Karandikar 2013 IJPHM, Karandikar 2014 Pt 2, Tavares 2026, Laakso 2019, Ståhl 2014, Abeni 2025, Albertelli 2022, Pálmai 2014, Jemielniak 1985, Tabaszewski 2022) are cited only as evidence and are not counted as new.

---

## 1. Query log

### 1a. WebSearch (access 2026-12-25)

| # | Mode | Query (abridged) | What it returned for S-B |
|---|---|---|---|
| W1 | ext | meta-analysis Taylor tool life exponent across studies compilation turning | No cross-study compilation or meta-analysis. Only textbooks and single studies |
| W2 | ext | Taylor tool life equation extrapolation accuracy outside tested cutting speed range validation | Lund text (Ståhl 2014) warns about extrapolation. No quantitative multi-study bounds |
| W3 | std | Karandikar Schmitz Abbas tool life uncertainty prediction interval Taylor Bayesian new cutting speed | mtrc.utk.edu author copies: 2012 JMS, 2013 MST, 2014 PE Pt 1/2 |
| W4 | std | "Assessment of commonly used tool life models in metal cutting" | Johansson et al. 2017 (Lund submitted manuscript) |
| W5 | ext | tool life database compiled from literature Taylor constants machine learning prediction new material | None |
| W6 | std | DeVor Anderson Zdeblick "tool life variation" | DeVor 1977 (title and metadata only) |
| W7 | ext | tool life model cross-validation "leave-one-out" cutting speed turning Taylor held-out condition | No leave-one-speed-out study. Leave-one-tool-out only (arXiv 2608.12163) |
| W8 | ext | hierarchical Bayesian tool life multiple datasets transfer prior Taylor turning 2020–2026 | None beyond the Karandikar single-dataset work |
| W9 | std | WebPlotDigitizer accuracy reliability validation study | Drevon 2016 (single-case graphs only) |
| W10 | std | Lindström "Cutting data field analysis and predictions" Taylor slopes CIRP 1989 | Secondary citations only |
| W11 | std | Johansson Hägglund Bushlya Ståhl "Sensitivity of Colding tool life equation" | Accepted manuscript (Lund) |
| W12 | std | Khadka 2025 "Predicting cutting tool life: models, modelling, and monitoring" | Metadata only |
| W13 | std | ISO 3685 tool-life testing statistical evaluation confidence interval regression annex | ISO 3685:1993 TOC lists Annex F "Evaluation of tool-life data". Content not read (paywalled) |
| W14 | std | tool life scatter coefficient of variation Wager Barash Ramalingam Watson | Classic tool-life distribution papers (metadata only) |
| W15 | std | change of wear mechanism Taylor tool life curve bend two regions | Textbook-level support; non-monotone vc–T for CBN |
| W16 | ext | meta-analysis tool wear turning MQL cryogenic effect size | No formal meta-analysis of turning tool wear |
| W17 | ext | ML tool life prediction dataset collected from published literature turning | None |
| W18 | std | Kantojärvi Colding prediction error outside modelling range | Kantojärvi 2024 (ATDE) and 2023 (AIME), both milling |
| W19 | ext | "tool life" Taylor constants "reported in the literature" compiled table variability | None. Secondary sources give scattered n ranges only |
| W20 | std | machinability database tool life predictions accuracy validation handbook | None specific |
| W21 | ext | Gaussian process tool life uncertainty cutting speed extrapolation Taylor mean function 2021–2025 | Karandikar 2026 (hybrid surrogate). Nothing else |
| W22 | std | Usui wear model constants calibrated at one cutting speed validated at other speeds turning | No multi-study test |
| W23 | std | Ermer Wu "effect of experimental error" optimum metal-cutting conditions | Ermer & Wu 1967 |
| W24 | ext | interlaboratory tool life test CIRP round robin turning scatter | No tool-life round robin located |
| W25 | std | digitized flank wear curves from published literature validate tool wear model WebPlotDigitizer | No tool-wear digitisation-error study located |

### 1b. Crossref (`api.crossref.org/works`, `query.bibliographic`, rows = 4)

The following queries were run: "Taylor tool life equation extrapolation uncertainty cutting speed", "tool life prediction interval confidence Taylor regression turning", "probabilistic tool life prediction untested cutting speed", "tool life equation validation across work materials Colding Taylor comparison", "Taylor exponent values literature survey tool materials", plus title lookups for every record in §2.
- The only on-topic new hits were the Lund/Seco Colding papers (Johansson 2017 ×2, Kantojärvi 2023) and Colantonio 2024 (already screened).
- Total-results counts from relevance queries (2–11 million) are meaningless and are not reported as hit counts.

### 1c. Europe PMC (data-availability frame; §3)

| Query | hitCount |
|---|---:|
| `(TITLE:"turning" OR ABSTRACT:"turning") AND (TITLE:"wear" OR ABSTRACT:"flank wear" OR ABSTRACT:"tool life") AND (ABSTRACT:"cutting speed" OR ABSTRACT:"cutting speeds") AND OPEN_ACCESS:y AND PUB_YEAR:[2015 TO 2026] AND HAS_FT:y` | **48** (all retrieved; full-text XML fetched for 48/48) |
| `(ABSTRACT:"Taylor" AND ABSTRACT:"tool life" AND (ABSTRACT:"turning" OR TITLE:"turning")) AND PUB_YEAR:[2015 TO 2026]` | 2 (two preprints; shows Europe PMC indexes engineering poorly) |
| Same, `AND OPEN_ACCESS:y` | 0 |

### 1d. Full texts read (local text extraction from author or OA copies)

- Johansson 2017 Procedia Manuf. (Lund submitted manuscript)
- Johansson 2017 J. Superhard Mater. (Lund accepted manuscript)
- Karandikar 2012 JMS (mtrc.utk.edu)
- Karandikar 2013 MST (mtrc.utk.edu)
- Karandikar 2021 JMS (OSTI accepted manuscript 3030562)
- Karandikar 2026 JMS (OSTI accepted manuscript 3384901; partial)
- Kundrák 2020 Tehnički vjesnik (Hrčak OA)

**Not fetched:**
- Johansson 2019 Lund thesis (>10 MB, over the fetch limit).
- Khadka 2025 review (paywalled; no OA copy located).

---

## 2. Threatening records

**Overlap scale.**
- **0**: none.
- **1**: background, or a threat to significance only.
- **2**: pre-empts a core component of S-B.
- **3**: pre-empts S-B as stated.

All DOIs returned `OK` from Crossref `/works/{doi}` on 2026-12-25.

| Citekey | Title | Year | Venue | DOI | Process | Access | Overlap | Justification |
|---|---|---|---|---|---|---|---|---|
| karandikar2021logistic | Physics-guided logistic classification for tool life modeling and process parameter optimization in machining | 2021 | J. Manuf. Syst. 59:522–534 | 10.1016/j.jmsy.2021.03.025 | **milling** (AISI 1018, uncoated carbide insert) | FULLTEXT (OSTI accepted ms.) | **2** | Tool-wear tests at **two speeds** (149.6 and 299.2 m/min) train classifiers. These are then used **probabilistically at three held-out speeds**: 89.8 (below the range), 224.4 (inside) and 448.8 m/min (above). The authors check whether the measured lives fall inside the predicted distribution.<br>• An NN "performs poorly when extrapolating". The log-transformed (Taylor-like) logistic model has the data "in the predicted distribution" at all three speeds, but under-predicts at 224.4 m/min (P(worn) = 0.9 at 35.5 min).<br>• This is the S-B unit design (two-speed calibration, held-out-speed interval check) at single-study level.<br>• Limits: milling only, one dataset, one or a few tests per held-out speed, no aggregate coverage.<br>• The validation lives (255.3 min at 89.7 m/min, 3.3 min at 448.8 m/min) match karandikar2013rw Tables 6–7, so this is **the same campaign reused** (inference). |
| karandikar2013rw | Tool life prediction using random walk Bayesian updating | 2013 | Mach. Sci. Technol. 17(3):410–442 | 10.1080/10910344.2013.806103 | milling + turning | FULLTEXT (mtrc.utk.edu) | **2** | **Milling:** the Taylor posterior is updated on one test each at 89.8, 224.4 and 374.0 m/min (Table 6). It is then compared with **3 replicate tests** at each of 149.6, 299.2 and **448.8 m/min, which is outside the update range** (Table 7).<br>• The least-squares fit gave 95% CIs of (0.232, 0.6786) for n and (−258, 2499) for C. The authors state that extrapolation outside the test range "is often not recommended".<br>• **Turning:** held-out (V, f) combinations lie inside the update speeds (Tables 11–12), as already noted in lit-C.<br>• So a single-study, held-out-speed (including extrapolated) probabilistic check with replicates already exists. No coverage statistic is computed. |
| karandikar2012spindle | Spindle speed selection for tool life testing using Bayesian inference | 2012 | J. Manuf. Syst. 31:403–411 | 10.1016/j.jmsy.2012.07.013 | milling (AISI 1018) | FULLTEXT (mtrc.utk.edu) | **2** | Value-of-information test-speed selection. The update uses 1900, 7500 and 7100 rpm (Table 4). Predictions at 2500 and 5000 rpm are checked against **3 tests each** (Table 5).<br>• At 2500 rpm, failures occurred at posterior probability ≤0.4, and all lives were below the Taylor prediction ("both models over-predicted").<br>• This is a documented single-study **miss**, the kind of event S-B would count. |
| karandikar2014bayes2 (lit-C) | Tool life prediction using Bayesian updating. Part 2: Turning … MCMC | 2014 | Precis. Eng. 38:18–27 | 10.1016/j.precisioneng.2013.06.007 | turning | FULLTEXT (lit-C) | 2 | Held-out (V, f) **combinations**, not held-out speeds. No coverage statistic. Lit-C inference: possible under-coverage at 230.42/0.61. |
| karandikar2014bayes1 | Tool life prediction using Bayesian updating. Part 1: Milling … discrete grid | 2014 | Precis. Eng. 38:9–17 | 10.1016/j.precisioneng.2013.06.006 | milling | METADATA (this round) | 1 | Prior built from a literature review. Its held-out design was not read in this round. |
| johansson2017sensitivity | Sensitivity of Colding tool life equation on the dimensions of experimental dataset | 2017 | J. Superhard Mater. 39(4):271–281 | 10.3103/S1063457617040074 | **turning** (C45E, cemented carbide) | FULLTEXT (Lund accepted ms.) | **2** | Data: 22 tool-life points (Table 1). The authors fit **1000 random subsets** of 5–17 points and evaluate each model on all 22 points, **including points not used**, and state that this covers "interpolation and extrapolation".<br>• Mean error on all 22 points is 2.11% (max 7.0%). The worst mean error is 13.0% with 7 points and 6.5% with 13 points.<br>• This is held-out evaluation of Colding in turning. It is deterministic (no intervals), uses one dataset and one lab, and has no coverage statistic. |
| johansson2017assessment | Assessment of commonly used tool life models in metal cutting | 2017 | Procedia Manuf. 11:602–609 | 10.1016/j.promfg.2017.07.154 | **turning** (7 work materials × 3 grades = 11 combinations, ≥5 tests each) | FULLTEXT (Lund submitted ms.) | 1 (2 for any "which law is best" sub-claim) | A multi-dataset comparison of Taylor, extended Taylor, Coromant and Colding (Table 3). **In-sample** average error:<br>• Colding: 4.0%<br>• Taylor: 17.9%<br>• extended Taylor: 11.9% and 10.8%<br>• Taylor fitted on mid-range points only (Table 4): 11.3%<br><br>No held-out points and no intervals. All data come from one tool maker (Seco). It **pre-empts a "which wear law transfers best across materials" angle**, but not coverage. |
| kantojarvi2024sensitivity | Sensitivity analysis of Colding's equation in side milling of medium carbon steel C45 E | 2024 | Adv. Transdiscipl. Eng. (SPS 2024) | 10.3233/ATDE240149 | milling | ABSTRACT (IOS Press page) | 1 | 46 points, 615,180 subset models. **Prediction error grows when extrapolating outside the modelled he and vc range.** Deterministic, milling. |
| kantojarvi2023predicting | Predicting tool life for side milling in C45 E using Colding and Taylor tool life models | 2023 | Adv. Ind. Manuf. Eng. 7:100126 | 10.1016/j.aime.2023.100126 | milling | METADATA + search snippet | 1 | Colding vs Taylor comparison for side milling. |
| karandikar2026active | Active learning using hybrid surrogate tool life modeling for machining process optimization | 2026 | J. Manuf. Syst. 87:97–111 | 10.1016/j.jmsy.2026.05.009 | milling (numerical validation), Ti-6Al-4V roughing (industrial) | FULLTEXT partial (OSTI accepted ms.) | 1 | A probabilistic interpolating model built from a Taylor fit plus a piecewise-linear model-error term. Extrapolation beyond the tested speeds **assumes zero model error at the range ends**. That is exactly the assumption S-B would test, but the paper does not test it. Validation reports convergence error (median 2.2% after 3 tests over 400 simulations), not coverage. |
| kundrak2020functions | Analysis of tool life functions in hard turning | 2020 | Tehnički vjesnik 27(1):166–173 | 10.17559/TV-20190712153727 | turning (100Cr6, CBN) | FULLTEXT (abstract and introduction read) | 1 (significance) | States that the vc–T curve has local extremes and distinct speed sections, and that Taylor "can describe correctly only its monotone decreasing phase". **The mechanism-linked failure of Taylor across speed regimes is already established**, so S-B's mechanism-clustering result would be expected, not surprising. |
| tavares2026integration (lit-C) | Integration of physics-based models and ML for tool wear prediction | 2026 | J. Manuf. Process. 174:646–668 | 10.1016/j.jmapro.2026.07.068 | review (turning + milling) | ABSTRACT (lit-C) | 1 | Meta-research on validation practice exists: OOD testing in 31.1% of 122 studies. It does not cover Taylor-family extrapolation coverage. |
| khadka2025predicting | Predicting cutting tool life: models, modelling, and monitoring | 2025 | IJAMT 136:3037–3076 | 10.1007/s00170-024-14961-2 | review | METADATA only | **UNKNOWN** | A tool-life model review with a Sandvik co-author (Hägglund). It **may** contain a cross-study model comparison. **Must be read before any novelty claim.** |
| lindstrom1989field | Cutting data field analysis and predictions — Part 1: Straight Taylor slopes | 1989 | CIRP Annals 38(1):103–106 | 10.1016/S0007-8506(07)62661-4 | turning (inferred from Colding/Sandvik lineage; UNKNOWN) | METADATA only | **UNKNOWN** | The title implies **prediction of Taylor slopes across cutting-data fields**. This could be older prior art on cross-condition extrapolation. **Must be read.** |
| devor1977variation | Tool life variation and its influence on the development of tool life models | 1977 | J. Eng. Ind. 99:578–584 | 10.1115/1.3439281 | UNKNOWN | METADATA only | 1 (UNKNOWN until read) | Classic statistical treatment of how tool-life scatter affects fitted models. |
| zdeblick1978strategy | An experimental strategy for designing tool life experiments | 1978 | J. Eng. Ind. 100:441–451 | 10.1115/1.3439459 | UNKNOWN | METADATA only | 1 | Design of tool-life tests under scatter. |
| ermer1967error | The effect of experimental error on the determination of the optimum metal-cutting conditions | 1967 | J. Eng. Ind. 89:315–322 | 10.1115/1.3610046 | UNKNOWN | ABSTRACT (secondary, via search summary) | 1 | Tool-life test error makes the minimum-cost speed an interval, not a point. Shows that uncertainty propagation from Taylor fits is half a century old. |
| wu1964rsm | Tool-life testing by response surface methodology — Part 1 | 1964 | J. Eng. Ind. 86:105–110 | 10.1115/1.3670464 | turning (UNKNOWN in this round) | METADATA only | 1 | Regression-based tool-life equations with statistical confidence. |
| wager1971hss | Study of the distribution of the life of HSS tools | 1971 | J. Eng. Ind. 93:1044–1050 | 10.1115/1.3428041 | UNKNOWN | METADATA only | 1 | Possible source of tool-life scatter (CV) priors. |
| ramalingam1977distributions | Tool-life distributions — Part 1: Single-injury tool-life model | 1977 | J. Eng. Ind. 99:519–522 | 10.1115/1.3439271 | UNKNOWN | METADATA only | 1 | Same use as wager1971hss. |
| drevon2016wpd | Intercoder reliability and validity of WebPlotDigitizer in extracting graphed data | 2016 | Behav. Modif. 41:323–339 | 10.1177/0145445516673998 | not machining | ABSTRACT (search summary) | 0 (relevant to R1) | High intercoder reliability, but only on single-case-design graphs. **No digitisation-error study for tool-wear curves was located**, so S-B must measure it itself. |

**Records found but not counted.** The search summary noted Moeyaert et al. 2016 (digitiser comparison) and Arsecularatne et al. 2006 (wear-rate turning points linked to mechanism changes), but neither DOI was verified in this round. ISO 3685:1993 Annex F ("Evaluation of tool-life data") is known from the table of contents only.

**Novelty answer to the five must-try angles:**
1. **Meta-analysis or compilation of Taylor exponents, or multi-study validation of Taylor or Colding:** none located. The nearest is the one-lab, 11-combination in-sample comparison in johansson2017assessment.
2. **Bayesian or probabilistic held-out-speed prediction:** exists at single-study level, with intervals checked by eye:
   - karandikar2012spindle, karandikar2013rw and karandikar2021logistic (milling, one AISI 1018 campaign reused)
   - karandikar2014bayes2 (turning, held-out combinations only)
   - No coverage statistic was located.
3. **Cross-study benchmark of tool-life models:** none outside the Lund/Seco group's single-source datasets.
4. **Data availability:** see §3.
5. **Digitisation error of tool-wear curves:** none located.

---

## 3. Data-availability sample

**Frame.** All 48 Europe PMC records from the query in §1c, ordered by publication date. Full-text JATS was fetched for 48/48; every record had a `<body>`. Coding is by one agent from the methods text, all figure captions and all table captions, extracted automatically, plus targeted full-text context searches. **No second coder.** The boundary between U and P is uncertain.

**Bias of the frame.** It is dominated by MDPI *Materials* and *Sci. Rep.*, and has no 2015–2016 hits. Regex detection flags Taguchi, RSM or orthogonal-array designs in 29/48 papers. Dedicated tool-life journals (Wear, IJAMT, JMPT, Procedia CIRP) are largely missing, so the frame **under-represents** classic tool-life testing.

**Codes.**
- **U (usable):** ≥3 cutting speeds with feed, ap, tool, work material and environment fixed, and with VB(t) or tool life reported per speed.
- **P (partial):** ≥3 speeds only inside a factorial or DOE with endpoint VB, VB(t) shown for only a subset, or unclear.
- **N:** not usable.
- **Excl:** not a primary experimental turning-wear study.
- **NS:** not stated.

| # | DOI | Yr | Short description | Design | ≥3 speeds, rest fixed | Wear data form | Tool replication | Code |
|---|---|---|---|---|---|---|---|---|
| 0 | 10.1039/d6ra04327e | 2026 | Gr–ZnO–SiC Al-MMC, dry/MQL | RSM | No | VB(t) for one condition | NS | N |
| 1 | 10.3390/ma19091850 | 2026 | D6AC PCBN hard turning | L16 | No | endpoint VBmax table | NS | N |
| 2 | 10.1038/s41598-026-50790-x | 2026 | PVD-AlN cermet, AISI 4340 (Jouini et al.) | 3 V × 2 f × 2 env, ap fixed | **Yes** (200/250/300) | tool life per setting (fig.); VB(t) (fig.) | NS | **U** |
| 3 | 10.1038/s41598-026-50824-4 | 2026 | Hastelloy C276 ML dataset | parametric | unclear | VB vs parameters | NS | N |
| 4 | 10.3390/ma19061274 | 2026 | AISI 304 cermet | 2 speeds | No | VB(t) | NS | N |
| 5 | 10.1038/s41598-026-42035-8 | 2026 | X38CrMoV5-1 ceramic | DOE; wear at 1 speed | No | VB(t) at 150 m/min | NS | N |
| 6 | 10.1038/s41598-026-40235-w | 2026 | Cryo-treated carbide, EN24 | Taguchi | No | tool life per run | NS | N |
| 7 | 10.1038/s41598-025-32693-5 | 2026 | Ultrasonic-assisted turning (UAT), Mg–SiC | RSM | No | endpoint wear | NS | N |
| 8 | 10.1038/s41598-025-29658-z | 2025 | CBN, CNN-LSTM | 3³ full factorial | in design | endpoint VB per trial | NS | P |
| 9 | 10.3390/ma18204714 | 2025 | Nanofluid MQL, stainless | L9 | No | none for VB | – | N |
| 10 | 10.1038/s41598-025-02263-w | 2025 | Deep-cryo-treated (DCT) WC, AISI 1045 | DOE (GRA) | No | endpoint VBmax | NS | N |
| 11 | 10.1038/s41598-025-97039-7 | 2025 | Trihybrid nanofluid MQL | CCD | No | endpoint | NS | N |
| 12 | 10.3390/nano15020130 | 2025 | CGI, coatings | 2 speeds | No | tool-life curves | NS | N |
| 13 | 10.3390/ma17246121 | 2024 | Ti-6Al-4V, graphite MQL | CCF | No | volume to criterion | NS | N |
| 14 | 10.1038/s41598-024-78657-z | 2024 | AISI 316 RSM | RSM | No | tool life per run | NS | N |
| 15 | 10.1016/j.heliyon.2024.e38299 | 2024 | MCDM machinability | L18 | No | tool life per run | NS | N |
| 16 | 10.1038/s41598-024-73669-1 | 2024 | Taguchi + AI | L18 | No | tool life per run | repeatability fig. | N |
| 17 | 10.3390/ma16124408 | 2023 | Bearing steel, MQL vs dry (Demirpolat et al.) | V × f × env factorial | **Yes** (30/90/150) | VB(t) (fig.) | NS | **U** |
| 18 | 10.3390/mi14061148 | 2023 | Microwave-treated WC | L9 | No | endpoint | NS | N |
| 19 | 10.3390/ma16041709 | 2023 | Residual stress vs VB | VB as factor | No | – | – | N |
| 20 | 10.3390/ma16020668 | 2023 | Coated carbide, AISI 4340 | multi-level DOE | unclear | endpoint VB per run | NS | P |
| 21 | 10.3390/ma16010339 | 2022 | EN36B RSM | 3³ full factorial | in design | endpoint VB table | NS | P |
| 22 | 10.3390/ma15155451 | 2022 | Hastelloy, green lubricants | DOE | No | SEM only | – | N |
| 23 | 10.3390/ma15124359 | 2022 | Grey cast iron (Tabaszewski et al.; already screened) | V only varied | **Yes** (210/314/433) | VB_C(t) per speed (fig.); Taylor fit | 2 edges at ≥1 speed | **U** |
| 24 | 10.3390/ma15062031 | 2022 | AISI 1045 cermet | 2 speeds | No | tool-life curves | NS | N |
| 25 | 10.3390/ma15051718 | 2022 | Bearing steel, surface state | VB as factor | No | – | – | N |
| 26 | 10.3390/ma15051630 | 2022 | Rotary tool, forces | – | – | – | – | Excl |
| 27 | 10.3390/ma15041472 | 2022 | Ti48Al2Cr2Nb (García-Martínez et al.) | V varied, f and ap fixed, 3 tool configs | **Yes** (40/50/60/70) | VB(L) and tool-life curves (fig.) | NS | **U** |
| 28 | 10.1007/s42452-022-04987-0 | 2022 | Fuzzy controller, images | – | No | – | – | N |
| 29 | 10.1007/s40799-021-00525-6 | 2022 | Ti Gr5 Taguchi | Taguchi | No | endpoint | NS | N |
| 30 | 10.3390/s21248431 | 2021 | Current/flux monitoring | wear classes | No | wear-area classes | – | N |
| 31 | 10.3390/ma14164427 | 2021 | Electro-contact heating | forces | No | – | – | N |
| 32 | 10.3390/ma14143773 | 2021 | 709M40 SVM | DOE | No | endpoint table | NS | N |
| 33 | 10.3390/ma14112799 | 2021 | TiB₂ coatings, Ti6Al4V | 1 condition | No | VB(L) | NS | N |
| 34 | 10.3390/ma13215011 | 2020 | TiMMC review | review | – | – | – | Excl |
| 35 | 10.3390/s20164377 | 2020 | Sensor TCM RSM | RSM, 3 levels | partial | VB growth for selected runs | NS | P |
| 36 | 10.3390/ma13143131 | 2020 | UAT system, simulation | simulation | – | – | – | Excl |
| 37 | 10.3390/ma13132998 | 2020 | Micro-turning Ti | DOE | No | – | NS | N |
| 38 | 10.3390/ma13112467 | 2020 | Grooving, PCD, AlSi | curves at 2 speeds, different f | No | VB(t) | NS | N |
| 39 | 10.3390/ma13051104 | 2020 | Ti-6Al-4V TOPSIS (Abbas et al.) | 3 V × 2 f × 2 ap × 4 lengths | **Yes** | VB at 4 **short** lengths (table) | NS | **U** (early wear only) |
| 40 | 10.3390/ma13041020 | 2020 | Iron-based superalloy, fractal (Zhang et al.) | V 60–180, f and ap fixed | Yes (5) | VB = 0.3 criterion; VB(t) captioned only for 60 m/min | new insert per test | P |
| 41 | 10.3390/mi11020168 | 2020 | Ultrasonic atomisation, Ti (Meng et al.) | V varied | **Yes** (30/40/50/60) | tool-life analysis per speed (fig.) | VB read ×3; tool NS | **U** |
| 42 | 10.3390/ma12233820 | 2019 | Ceramic tools, 40Cr (Chen et al.) | V 100/200/300, f and ap fixed | **Yes** | VB(t) (fig.) | "each test was replicated three times" | **U** |
| 43 | 10.3390/ma12172822 | 2019 | WC–Co, Ti6Al4V mechanisms (Saketi et al.) | V 45/60/90/115 at f = 0.15 | **Yes** | VB(t) 0.5–3 min (fig.); wear rates | "repeated twice" | **U** (mechanism per speed: attrition vs diffusion) |
| 44 | 10.3390/ma11091598 | 2018 | AA2024 adhesion | combinations | No | adhesion thickness | – | N |
| 45 | 10.1016/j.dib.2018.04.003 | 2018 | Al-1061 HSS dataset | DOE | No | TWmax per run | – | N |
| 46 | 10.1016/j.jare.2017.05.004 | 2017 | Laser-assisted machining (LAM), IN718 | trials P1–P16 | unclear | VB(L) per trial (fig.) | – | P |
| 47 | 10.3390/ma10020152 | 2017 | UNS A97075 adhesion | combinations | No | adhesion | – | N |

Crossref verified (`OK`) the DOIs of all U rows, row 40 and row 46.

**Summary (Wilson 95% intervals).**
- Eligible: 45 (48 minus 3 Excl).
- **U = 8/45 = 18% (9–31%).**
- U + P = 14/45 = 31% (20–46%).
- **Explicit tool replication at each speed:** 2/45 = 4% (1–15%), rows 42 and 43. Row 23 adds partial replication (two edges at at least one speed).
- **Stated uncertainty intervals for the tool-life law:** 0/8 U papers. A context search found no "confidence interval", "prediction interval" or error-bar statement tied to a Taylor fit.
- **Wear-mechanism change reported per speed:** clearly in 1/8 (row 43). Row 23 cites a speed-linked mechanism change only from the literature.

**What the sample means for S-B:**
1. The units S-B needs exist, but at about **one in five** OA turning wear papers in this frame.
2. They almost never carry **replicates** or **stated intervals**. S-B's phrase "within their stated uncertainty intervals" therefore has **no referent** in the source studies. The intervals would have to be constructed by us.
3. A broader legal-OA frame would probably add units:
   - Procedia CIRP and Procedia Manufacturing (fully OA)
   - MDPI JMMP, Machines, Metals, Lubricants and Coatings
   - J-STAGE
   - The estimate is 20–40 more usable studies. **This is an inference, not measured.**
4. Each usable study yields 1–4 condition series of 3–5 speeds. That is roughly 2 extrapolation units per series, but they cluster heavily within studies.

---

## 4. Power estimate (`statistical-power` skill)

**Estimand.** Empirical coverage, p, of nominal 90% predictive intervals for held-out-speed tool life. H0: p = 0.90. H1: p < 0.90 (S-B predicts under-coverage, which justifies one-sided). Two-sided values are also given. α = 0.05.

**Method.** Exact binomial power. The minimum n is the smallest n for which power ≥ target holds at n through n+4; this guard handles the sawtooth of discrete power. The skill's `power.py` normal-approximation `one_proportion` gives a cross-check.

**Clustered design.** A Monte Carlo with study-level beta-binomial coverage, analysed with a one-sided cluster-robust t-test (df = S − 1), 2000 replicates per cell, seed 20261225. The Monte Carlo SE of power is about 0.01. numpy 1.26.4, scipy 1.15.3, statsmodels 0.14.6. Script: scratchpad `scripts/sb_power.py`; it is not in the repo.

### A. Independent units, exact binomial

| True coverage | n for 80% power, one-sided | n for 80% power, two-sided | n for 90% power, one-sided | Skill normal approximation (two-sided, 80%) |
|---|---:|---:|---:|---:|
| 0.60 | 16 | 16 | 18 | 15 |
| **0.70** | **29** | 29 | 37 | 30 |
| 0.75 | 44 | 49 | 59 | 49 |
| 0.80 | 89 | 94 | 115 | 98 |
| 0.85 | 284 | 334 | 390 | 341 |

**Sensitivity at a fixed N (one-sided power against true coverage 0.70 / 0.75 / 0.80):**
- N = 10: 0.35 / 0.22 / 0.12
- N = 20: 0.76 / 0.59 / 0.37
- N = 30: 0.84 / 0.65 / 0.39
- N = 40: 0.94 / 0.82 / 0.56
- N = 60: 0.99 / 0.91 / 0.68

**Precision.** If 75% coverage is observed, the 95% Clopper–Pearson interval is:
- (0.51, 0.91) at N = 20
- (0.54, 0.88) at N = 30
- (0.62, 0.85) at N = 60

### B. Clustered units

The realistic case is S studies × m held-out speeds per study, with between-study ICC on coverage. The test is conservative: simulated Type I error was 0.004–0.026 against nominal 0.05, so the powers below are slight underestimates.

| ICC | m | Power vs 0.70 at S = 10 / 15 / 20 / 30 studies |
|---|---|---|
| 0.0 | 2 | 0.47 / 0.74 / 0.91 / 0.96 |
| 0.1 | 2 | 0.43 / 0.69 / 0.87 / 0.97 |
| 0.3 | 2 | 0.40 / 0.60 / 0.80 / 0.94 |
| 0.3 | 3 | 0.50 / 0.71 / 0.86 / 0.97 |

With m = 1 the cluster-robust t-test loses power relative to exact binomial (0.57 against 0.76 at N = 20). Use exact binomial when m = 1.

### C. Mechanism-clustering test (one-sided Fisher exact, α = 0.05)

| Flagged fraction | Miss rate if flagged vs unflagged | Power at N = 20 / 30 / 45 / 60 / 90 |
|---|---|---|
| 0.33 | 0.60 vs 0.15 | 0.44 / 0.68 / 0.87 / 0.95 / 0.99 |
| 0.33 | 0.50 vs 0.20 | 0.21 / 0.35 / 0.53 / 0.66 / 0.84 |
| 0.20 | 0.50 vs 0.20 | 0.15 / 0.26 / 0.41 / 0.52 / 0.70 |

**Reading.**
- Separating 90% nominal from 70% actual coverage needs **about 29 independent units, or about 15–20 studies × 2 extrapolation units** for 80% power.
- Separating 90% from 75% needs about 45–50 independent units. Separating 90% from 80% needs about 90.
- The **mechanism-clustering sub-claim is underpowered** unless the effect is large and at least one-third of units carry a mechanism-change flag. The sample found such a flag in about 1 of 8 usable studies.
- Multiplicity applies if coverage is tested for four laws × two variance sources. Pre-register one primary law and one primary variance source.

> UNCERTAIN: the effect sizes (true coverage 0.70–0.80, ICC 0.1–0.3, miss rates) are planning assumptions, not estimates. The only quantitative anchors are the single-study misses in karandikar2012spindle and karandikar2014bayes2 (lit-C inference). Smallest effect of interest (SESOI) proposal: a coverage deficit of 0.15, from 0.90 to 0.75. Below that, a practitioner would only widen intervals slightly.

---

## 5. Critical appraisal (`scientific-critical-thinking`)

### Critical issues (threaten S-B as written)

1. **Identification failure of "fit on two speeds".**
   - A Taylor law (2 parameters) fitted on two speeds with one life each has **zero residual degrees of freedom**. The prediction interval cannot come from the data. It must be imported from replicate scatter, which 2 of 45 papers report, from an assumed CV prior, or from a Bayesian prior.
   - The coverage test would then test **the analyst's variance assumption**, not the law.
   - Extended Taylor (3–4 parameters) and Colding (5 parameters, varying h_e) are **not identifiable** from a speed-only series at fixed feed. In such a series they reduce to Taylor.
   - A Usui rate law needs contact stress and temperature at each speed, which almost no source reports. In practice it reduces to a power law in speed.
   - **The "four laws" comparison therefore largely collapses to one law plus a VB(t) power-law variant.**
2. **"Stated uncertainty intervals" do not exist in the sources.** None of the 8 usable papers states intervals for its tool-life fit.
3. **The independent unit is the study, not the held-out point.** Same-lab series share material lots, readers and microscopes. Treating study × speed × condition as independent is pseudoreplication. §4B shows that about 15–20 studies are needed.

### Important issues

4. **Significance.**
   - That Taylor holds only in a limited speed window is textbook. It is documented in kundrak2020functions, johansson2017assessment (Table 4), kantojarvi2024sensitivity and karandikar2013rw ("often not recommended").
   - Under-coverage at extrapolated speeds is therefore the *expected* result. Mechanism-linked failures are expected too (kundrak2020functions; Trent & Wright-type textbook knowledge).
   - A positive result would confirm folklore with numbers. A null would be surprising but is the outcome the design has least power to establish.
5. **Selection bias.**
   - Authors publish speed ranges where Taylor "works", because they choose the speeds. This biases coverage upward.
   - Studies with a visible mechanism change may be over-represented in papers about wear mechanisms, which biases the clustering test.
6. **Digitisation error (R1) is unquantified for wear curves.**
   - Tool life read at the VB = 0.3 mm crossing is very sensitive to VB digitisation error where the curve is flat (steady-state region) and insensitive where it is steep. This is inference from geometry.
   - A re-digitisation study is required, and it is itself a small contribution, since none was located.
7. **Reuse of datasets.** The Karandikar milling validation data recur across the 2012, 2013 and 2021 papers. For turning, the Karandikar 2013 and 2014 turning analyses appear to share one campaign (inference), so the closest prior art is effectively **one or two campaigns**.

### Strengths

- Desk only.
- The falsifier is explicit.
- Units exist. 8 of 45 OA papers are usable, and the broader literature is larger.
- The question addresses a real practice: tool-life extrapolation from 2–3 tests, which is exactly what the Karandikar/ORNL line and the Seco/Lund Colding line try to minimise.

---

## 6. Verdict

| Criterion | Judgement | Basis |
|---|---|---|
| **Novel?** | **Partly; narrow.** The single-study design is pre-empted: two-speed calibration, a probabilistic prediction at a held-out (including extrapolated) speed, and a check of whether observed lives fall inside it. The pre-emption is overlap 2 from karandikar2021logistic, karandikar2013rw and karandikar2012spindle (milling), and from karandikar2014bayes2 (turning, held-out combinations). Held-out deterministic evaluation of Colding in turning is also pre-empted (johansson2017sensitivity). **Not located:** a *multi-study* coverage statistic for Taylor-family extrapolation in turning. Two unread records could still pre-empt it (khadka2025predicting, lindstrom1989field). | §2 |
| **Feasible?** | **Not as written.** Two-speed fits are unidentified for interval width, and three of the four laws are unidentifiable from speed-only series. "Stated intervals" do not exist in the sources. Mechanism labels are too sparse for the clustering test. It is **feasible after redesign** (below), provided a wider OA frame yields at least about 15–20 independent studies. | §3, §4, §5 items 1–3 |
| **Significant?** | **Low to moderate.** Expected direction, textbook background, and a modest engineering payoff. Significance rises only if the output is a **reusable quantity**: an empirically calibrated extrapolation-error model that others can plug into Bayesian or Taylor updating instead of the ad hoc 10–20% likelihood SDs (karandikar2013rw §Discussion; karandikar2014bayes2 §7). | §5 item 4 |

**Rejected wordings.** These are already done, or not supportable:
- "First probabilistic prediction of tool life at an untested cutting speed."
- "Taylor/Colding fail outside the tested range."
- "Wear-law intervals under-cover where the mechanism changes" as a confirmatory claim.

**Claim that survives, precisely worded (descriptive benchmark):**

> "Across S independently published turning studies (S ≥ 15; legally accessible, coded by two raters) that report tool life or VB(t) at ≥3 cutting speeds with feed, depth of cut, tool and work material fixed, we estimate the empirical coverage of nominal 90 % predictive intervals for the **held-out extreme speed** when a two-parameter Taylor law is calibrated on the remaining speeds. The scatter term is set by a pre-registered rule: within-study replicates where reported, otherwise a **leave-one-study-out pooled error model** fitted to the other studies' log-prediction errors as a function of extrapolation distance |ln(V_target/V_nearest)|. Coverage is reported separately for interpolation and extrapolation, with digitisation error measured by blinded re-digitisation. Mechanism-linked clustering is exploratory."

**Why this rewording matters.** The pooled, leave-one-study-out error model removes the zero-degrees-of-freedom problem. Each study contributes only point predictions, and the interval comes from the *reference class* of other studies. The deliverable becomes an **empirical "extrapolation penalty" curve**: predictive log-error SD against log-speed extrapolation ratio. That is reusable and is the only part with clear significance.
> UNCERTAIN: this reframed "reference-class extrapolation error for Taylor" was **not** novelty-searched in this round. It must get its own attack: queries on "reference class forecasting tool life", "pooled prediction error Taylor extrapolation distance", and Sandvik/Seco internal-data papers.

**Overall recommendation.** **Do not promote S-B as is.** Keep it as the *desk fallback* only in the reframed form above, and only if all three gates pass:
- **G1:** khadka2025predicting and lindstrom1989field are read and do not pre-empt it.
- **G2:** a wider OA frame yields ≥15 independent usable studies.
- **G3:** a re-digitisation pilot on rows 23, 42 and 43 shows tool-life digitisation CV well below the expected between-study prediction error.

---

## 7. Next steps (owner: integrator or next agent)

1. Read khadka2025predicting (IJAMT 2025; request it through the library) and lindstrom1989field (CIRP Annals 1989). Also read devor1977variation and ermer1967error for prior statistical treatment.
2. Once the quotas reset, run OpenAlex cited-by chases on karandikar2021logistic (10.1016/j.jmsy.2021.03.025), johansson2017assessment (10.1016/j.promfg.2017.07.154) and johansson2017sensitivity. Semantic Scholar needs an `S2_API_KEY`.
3. Extend the data frame:
   - Crossref `filter=from-pub-date:2015,container-title:Procedia CIRP` (and Procedia Manufacturing), queries "tool life" "cutting speed" turning.
   - MDPI JMMP, Machines and Metals via DOAJ.
   - J-STAGE.
   - Code with two raters and report Cohen's κ for U/P/N.
4. Digitisation pilot: two raters, blinded, each digitising rows 23, 42 and 43 twice. Report the SD of VB, the SD of time at VB = 0.3 mm, and the propagated SD of Taylor n.
5. Novelty-attack the reframed "reference-class extrapolation penalty" claim before any design work.
6. Integrator: proposed `SOURCES.md` rows for the new records in §2. Proposed CLAIMS:
   - karandikar2013rw Tables 6–7 (FULLTEXT)
   - karandikar2021logistic validation at 89.8, 224.4 and 448.8 m/min (FULLTEXT)
   - johansson2017sensitivity errors of 2.11% and 13.0% (FULLTEXT)
   - johansson2017assessment Table 3 averages (FULLTEXT)

**Files.** Only this file was written. No other repo file was edited and nothing was committed. Downloaded PDFs stayed in the session's tool-results folder and in scratchpad copies used for text extraction. None were placed in the repo.
