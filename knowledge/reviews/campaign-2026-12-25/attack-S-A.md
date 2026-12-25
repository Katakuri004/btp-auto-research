**Skills invoked:** `paper-lookup` (K-Dense; Crossref, OpenAlex single-DOI, Semantic Scholar single-DOI, Unpaywall, CORE, Europe PMC, arXiv, Zenodo, DataCite, plus the bundled `openalex_abstract.py`, `jats_to_text.py` and `arxiv_atom.py` parsers), `citation-management` (K-Dense; `doi_to_bibtex.py` for all 17 DOIs below, 17/17 converted, cross-checked against Crossref/DataCite title, first author and year), `scientific-critical-thinking` (K-Dense; used for §4, the verdict). No repo file other than this one was edited. Nothing was committed.

# Attack on S-A · Is structured flank-wear label error, and its effect on rankings, decisions and transfer, already done?

**25 December 2026 · Campaign 2026-12-25 · Adversarial novelty review of candidate S-A in `candidates-v2.md`.** The brief was to look only for evidence *against* S-A. Records already reported in `lit-E-metrology.md`, `lit-A-evaluation-labels.md` or `already-screened.txt` are not re-reported; they appear as context only, marked *(screened)*.

Access tags (same as lit-E): **FT** full text read (legal OA copy), **FT-part** part of a legal full text read, **Abs** abstract read, **Refs** Crossref metadata plus the deposited reference list read, **Meta** metadata only, **Snip** a claim seen only in a search-engine summary and **not verified** (never used as evidence of what a paper did).

---

## 1. Query log

Access date for every call: 2026-12-25. Generic client `btp-lit-agent/1.0`; no personal data in any query. OpenAlex *search* was not used (daily budget already exhausted today); OpenAlex single-DOI lookups still worked and were used for abstracts.

### 1a. The three named targets

| Target | What was tried | Outcome |
|---|---|---|
| Gültekin 2026, 10.1007/s11665-026-15718-6 | Crossref record + reference list (48 refs); Unpaywall; Springer HTML and PDF (WebFetch and curl); Springer meta API; Semantic Scholar; 2 WebSearches | Crossref: single author, published online 21 Dec 2026, no abstract deposited. Unpaywall: closed, no repository copy. Springer: HTTP 503 every time. Springer meta API: HTTP 502. Read: **reference list only** (Refs) + search summaries (Snip). |
| García-Pérez 2023, 10.1016/j.jmsy.2023.03.005 | Crossref; Elsevier API (no key); Unpaywall; Semantic Scholar; ResearchGate and OUCI via WebFetch; 1 WebSearch (extended) | No abstract on Crossref, OpenAlex or Semantic Scholar. Unpaywall: closed. ResearchGate and OUCI: HTTP 403. Read: Meta + Snip only. |
| Tavares 2026, 10.1016/j.jmapro.2026.07.068 | Crossref; OpenAlex DOI lookup; Elsevier API; ScienceDirect via WebFetch, curl and the in-app browser; CORE; 2 WebSearches | Article is **open access, CC BY 4.0** (Elsevier `openaccessUserLicense`; OpenAlex `is_oa: true`). Abstract read via OpenAlex. Full text **not** read: ScienceDirect returned 403 to WebFetch/curl and a CAPTCHA page in the in-app browser (not attempted, per rules); the Elsevier API needs a key. A human can open it normally. |

### 1b. Searches

| # | Database | Exact query (abridged only where marked …) | Hits reported | Screened | New records kept |
|---|---|---|---:|---:|---|
| CR1 | Crossref `query.bibliographic` | `gauge repeatability reproducibility flank wear measurement` | 1,104,886 | 20 | 0 (GR&R method texts only) |
| CR2 | Crossref | `measurement system analysis tool wear inspection operators` | 11,512,526 | 15 | 0 (first attempt HTTP 429; retried) |
| CR3 | Crossref | `inter-rater reliability flank wear measurement` | 1,560,158 | 15 | 0 (all medical/education) |
| CR4 | Crossref | `tool wear measurement error machine learning label noise regression` | 5,266,852 | 15 | 0 |
| CR5 | Crossref | `errors-in-variables tool condition monitoring` | 1,648,734 | 15 | 0 |
| CR6–8 | Crossref title lookups | Segonds 2013; Denkena 2023 DIB; Hirsch 2026 (from W7, W8 leads) | — | 4 each | segonds2013variability, denkena2023multivariate |
| CR9–11 | Crossref | Faber & Kowalski 1997 title; DiFoggio 1995 title; `tool wear label noise robustness injected noise regression flank wear` | — / — / 446,535 | 5 each | faber1997improved, difoggio1995misconceptions; 0 from the topic query |
| CR12–14 | Crossref | Sortino 2003 title; Pfeifer & Wiegers 2000 title; `comparison of manual and automated flank wear measurement operators variability turning inserts` | — / — / 43,144 | 5 each | 0 (Sortino and Pfeifer resolved, but no abstract anywhere; not described) |
| CR15–18 | Crossref | `evaluation of measurement uncertainty of flank wear width GUM`; `intraclass correlation tool wear measurement operators`; `influence of operator on tool wear measurement microscope`; `label noise tool condition monitoring deep learning noisy wear labels` | 3.4M; 1.9M; 2.8M; 484k | 12 each | 0 |
| CR19 | Crossref, from 2026-01-01 | `telecentric flank wear segmentation turning inserts illumination repeatability measurement` | 87,762 | 10 | 0 (no published TIM paper for the Nouioua dataset found) |
| CR20 | Crossref, from 2025-06-01 | `flank wear measurement uncertainty repeatability reproducibility` | 118,817 | 20 | 0 new (Gültekin and Lu 2026 resurfaced) |
| CR21 | Crossref `query.author`, from 2025-06-01 | `Mourad Nouioua` (active 2026 turning-uncertainty group) | 3,414 | 40 | saidi2026jointoptimisation |
| CO1 | CORE v3 search | `("flank wear" AND (operators OR "inter-observer" OR "gauge R&R" OR reproducibility) AND (measurement AND uncertainty))` | 27 | 20 | saidi2026jointoptimisation, zhang2018robust; Xiang 2026 abstract (screened) |
| EP1 | Europe PMC full text | `"flank wear" AND ("gauge R&R" OR "gage R&R" OR "measurement system analysis" OR "repeatability and reproducibility")` | 2 | 2 | 0 (drag finishing; drilling MCDM) |
| EP2 | Europe PMC full text | `"flank wear" AND ("inter-observer" OR "interobserver" OR "inter-rater" OR "different operators" OR "several operators")` | 0 | 0 | 0 |
| EP3 | Europe PMC full text | `"tool wear" AND ("label noise" OR "noisy labels" OR "label uncertainty" OR "annotation uncertainty")` | 5 | 5 | kucharski2025multitask (context only) |
| AX1–6 | arXiv API | e.g. `abs:"tool wear" AND (abs:"label noise" OR abs:"measurement error" OR …)`; `abs:"tool wear" AND abs:label`; `abs:"tool wear" AND abs:uncertainty`; `abs:"noisy labels" AND abs:regression AND (…ranking…)`; `abs:"inter-rater" AND abs:"ranking" AND …` | 0; 5; 1; 3; 0; 0 | all | 0 |
| W1 | WebSearch (extended) | `"Trustworthy Tool Flank Wear Prediction" Gültekin integrity-aware uncertainty-calibrated` | 9 links | 9 | Gültekin snippets |
| W2 | WebSearch | Gültekin + `Kaggle CNC lathe … duplicates leakage conformal stacked Ridge …` | 10 | 10 | brili2026dataset (lead) |
| W3 | WebSearch (ext.) | `"flank wear" "gauge R&R" OR "gage R&R" OR "measurement system analysis" operators microscope turning insert` | 9 | 9 | 0. **No flank-wear GR&R found** |
| W4 | WebSearch (ext.) | `"tool wear" "label noise" OR "noisy labels" OR "label uncertainty" regression model ranking measurement error flank wear ground truth` | 9 | 9 | Gültekin snippet; 0 injected-label-noise studies |
| W5 | WebSearch (ext.) | `tool wear measurement "inter-observer" OR "interobserver" OR "operator-to-operator" variability flank wear width VB reproducibility study` | 9 | 9 | 0 |
| W6 | WebSearch (ext.) | `CIRP cooperative work round robin tool life testing flank wear measurement scatter laboratories` | 9 | 9 | 0 (one undated UMich cooperative tool-life report, tool-life scatter, not measurement; not used) |
| W7 | WebSearch (ext.) | `tool wear prediction "measurement uncertainty" labels "VB" reference measurement uncertainty propagated to model evaluation turning 2025 OR 2026` | 10 | 10 | denkena2023multivariate, segonds2013variability (leads) |
| W8 | WebSearch (ext.) | `tool replacement decision "measurement error" OR "imperfect inspection" flank wear threshold misclassification probability false replacement` | 9 | 9 | 0 |
| W9 | WebSearch (ext.) | `surface roughness prediction machine learning "measurement uncertainty" of roughness labels affects model comparison OR ranking` | 10 | 10 | 0. **No roughness label-noise ranking study found** |
| W10 | WebSearch (ext.) | `drill wear OR "tool wear" measurement operators variability "repeatability and reproducibility" image-based wear measurement validation study` | 10 | 10 | humpf2026framework |
| W11 | WebSearch | `"pervasive label errors in test sets destabilize machine learning benchmarks" Northcutt ranking` | 10 | 2 | northcutt2021pervasive |
| W12 | WebSearch (ext.) | `tool wear image segmentation "multiple annotators" OR "inter-annotator agreement" OR "annotator variability" flank wear dataset` | 10 | 10 | 0 |
| W13 | WebSearch (ext.) | `built-up edge adhesion obscures flank wear boundary measurement error VB microscope turning low cutting speed overestimation` | 9 | 9 | 0. **No quantification of deposit-induced VB bias found** |
| W14 | WebSearch | `"annotation shift" OR "label shift" across sites apparent domain shift caused by labelling protocol differences transfer evaluation` | 10 | 10 | castro2020causality (via follow-up) |
| W15 | WebSearch | `JCGM 106:2012 … conformity assessment specific risk false acceptance guard band` | 10 | 3 | jcgm2012conformity (then BIPM PDF read) |
| W16 | WebSearch (ext.) | `Verschleißmarkenbreite Messunsicherheit Wiederholbarkeit Bediener Mikroskop Werkzeugverschleiß Messung` | 9 | 9 | toolspy2006trade, obermair2008abrascan |
| W17 | WebSearch (ext.) | `后刀面磨损 测量 不确定度 OR 测量误差 刀具磨损 标签 噪声 车削` | 9 | 9 | 0 verifiable (only percentage agreement figures from a patent and a blog-level summary; not used) |
| W18 | WebSearch | `ToolSpy WZL Schmitt Hermes … 8 µm microscope 40 µm` | 10 | 10 | 0 (original study not found) |
| W19 | WebSearch (ext.) | `"tool wear" OR "flank wear" "heteroscedastic" measurement noise increases with wear level observation error state-space OR Wiener OR Gaussian process` | 10 | 10 | 0 |
| W20 | WebSearch (ext.) | `tool wear deep learning robustness "label noise" injected Gaussian noise added to wear labels experiment …` | 10 | 10 | 0 (all input-noise robustness) |
| W21 | WebSearch | `ISO 3685 flank wear measurement procedure microscope accuracy "0.01 mm" OR "±0.01" …` | 10 | 10 | 0 (no precision clause verified) |
| W22 | WebSearch (ext.) | `García-Pérez "in situ tool wear detection" turning inserts … thesis …` | 10 | 10 | García-Pérez snippets |
| W23–24 | WebSearch | Tavares title + `checklist measurement uncertainty`; Tavares + `repositorio unicamp OR preprint OR SSRN` | 10 each | 10 each | 0 (no repository copy) |
| W25 | WebSearch (ext.) | `tool wear transfer learning cross-dataset "label definition" OR "VBmax" versus "average VB" inconsistency labels between laboratories …` | 10 | 10 | 0 (practice heterogeneity only) |
| W26 | WebSearch (ext.) | `"measurement error" in response variable changes "model selection" OR "ranking of models" simulation differential versus nondifferential heteroscedastic …` | 9 | 9 | 0 |
| W27 | WebSearch (ext.) | `tool life determination uncertainty flank wear criterion VB 0.3 mm measurement uncertainty propagation …` | 10 | 10 | 0 |
| W28 | WebSearch (ext.) | `flank wear measured before and after etching OR chemical cleaning remove adhered material insert VB difference …` | 9 | 9 | 0 (etching is practised; difference not quantified) |
| W29 | WebSearch (ext.) | `"USB microscope" OR "digital microscope" low-cost flank wear measurement accuracy compared with "toolmaker's microscope" …` | 9 | 9 | 0 |

Full-text retrievals that worked: Zenodo record and ReadMe/CSV of Brili 2026 (small text files only; images not downloaded); MDPI *Metrology* HTML (Humpf 2026, first 100k of 146k characters); Europe PMC JATS for Denkena 2023 and Castro 2020; BIPM PDF of JCGM 106:2012 (title page, table of contents and introduction); the trade-press page on ToolSpy; the Werkstatt+Betrieb 5/2008 PDF (Obermair) via `pdftotext`.

---

## 2. Resolution of the three named targets

**gultekin2026trustworthy** · *Trustworthy Tool Flank Wear Prediction: An Integrity-Aware and Uncertainty-Calibrated Machine-Learning Framework* · 2026 · J. Mater. Eng. Perform. · [10.1007/s11665-026-15718-6](https://doi.org/10.1007/s11665-026-15718-6) · Crossref OK · **Access: Refs + Snip.**
- What the deposited reference list shows (verified): it cites the Kaggle "Flank wear of CNC lathe tool insert" dataset (2021) and ISO 3685:1993, so the data are **turning** (process inferred from the dataset title; not confirmed from the paper text). It cites conformal prediction (Vovk 2005; Lei et al. 2018; Angelopoulos & Bates 2023), leakage (Kapoor & Narayanan 2023), SHAP/PDP/ICE, the FAIR principles, and tree ensembles and stacking (Wolpert 1992; XGBoost, LightGBM, CatBoost).
- The reference list contains **no** measurement-system-analysis, GR&R, GUM, inter-rater, repeatability or label-noise source.
- Snip only (unverified, not used as evidence): the integrity audit appears to concern a corrupted or injected range error and wear values generated from a published regression equation instead of being measured. Keywords appear to be conformal prediction, data integrity, data leakage, XAI and UQ.
- **Assessment:** On the evidence available, "integrity" means *data corruption and provenance* in a public Kaggle table, not reader/remount precision of VB. It does not appear to model label measurement error structure. **Overlap with S-A: 1/3, UNCERTAIN** until the text is read. A human with Springer access should check one thing: whether any section reports VB measurement repeatability or treats label noise.

**garciaperez2023insitu** · *CNN-based in situ tool wear detection: A study on model training and data augmentation in turning inserts* · 2023 · J. Manuf. Syst. 68:85–98 · [10.1016/j.jmsy.2023.03.005](https://doi.org/10.1016/j.jmsy.2023.03.005) · Crossref OK · **Access: Meta + Snip.**
- Snip only: a binary CNN classifier (worn vs not worn) for LPT-casing turning inserts, using a multi-perspective camera, augmentation and class weighting. Accuracy up to 97.8 % and MCC 0.955; models fail on rhombic inserts.
- If the snippet is right, the task is classification from images, not VB measurement. Nothing seen indicates a reader or remount repeatability study. That cannot be confirmed without the text: still closed, still unread. **Overlap 0–1/3, UNCERTAIN.**

**tavares2026integration** · *Integration of physics-based models and machine learning approaches for tool wear prediction in machining* · 2026 · J. Manuf. Process. · [10.1016/j.jmapro.2026.07.068](https://doi.org/10.1016/j.jmapro.2026.07.068) · Crossref OK · **Access: Abs (OpenAlex). OA CC BY, full text not reachable by automated legal means today.**
- The abstract's audit axes are: heterogeneous reporting of targets, sensing chains, validation protocols and deployment assumptions; partitioning (59.0 % within-dataset); OOD testing (31.1 %); no cross-machine validation; no drift detection; incomplete timing; sustainability boundaries declared in 3.3 %. It also gives a minimum reporting checklist.
- The abstract says nothing about label measurement uncertainty, or about comparing reported error with VB repeatability. "Heterogeneous reporting of targets" could include the VB definition and measurement method, so the checklist may ask authors to report how VB was measured.
- **Overlap 1/3, UNCERTAIN.** Phase 3 of S-A (a literature audit of reported error against a measured floor) is not visible in the abstract. It must be checked in §§ on targets and the checklist before Phase 3 is claimed.

---

## 3. Threatening records (new, not in lit-A/lit-E/already-screened)

Overlap score: 0 = no overlap; 1 = touches one ingredient; 2 = pre-empts one S-A structure or output conceptually or in another field; 3 = same process, same structure, same outcome.

### 3a. Machining and metrology records

| citekey | Title | Year | Venue | DOI | Process | Access | What it does that overlaps S-A | Score |
|---|---|---|---|---|---|---|---|---:|
| saidi2026jointoptimisation | Joint optimisation of cutting parameters and tool-replacement policy in dry hard turning of X210Cr12 steel: A wear-kinetics and uncertainty-aware decision framework | 2026 | Ironmaking & Steelmaking | [10.1177/03019233261514972](https://doi.org/10.1177/03019233261514972) | **turning** (Al₂O₃-TiC, 56 HRC; 3×3 speed–feed, one edge per condition, VB at 4, 8, 12 min) | Abs (CORE) | Six MCDM methods rank 27 cutting/replacement *policies* "under weighting and measurement uncertainties". Kendall's W = 0.58 between rankings. LOCO errors exceeded row-wise CV errors by up to 188 %. Extrapolated tool-life estimates remained uncertain. | **1.** The nearest turning work that asks whether measurement uncertainty changes a ranking. But it ranks *process policies*, not ML models. Its uncertainty is not a measured reader/remount structure (its nature is UNKNOWN from the abstract). It has one edge per condition. Same group as saidi2025stellite and the Nouioua telecentric dataset (lit-E): **a group to watch.** |
| zhang2018robust | Robust Tool Wear Monitoring Using Systematic Feature Selection in Turning Processes With Consideration of Uncertainties | 2018 | J. Manuf. Sci. Eng. | [10.1115/1.4040267](https://doi.org/10.1115/1.4040267) | **turning** (4140 → Inconel 718; Ti-6Al-4V) | Abs (CORE) | A type-2 fuzzy basis function network estimates "uncertainty bounds associated with tool wear measurement". Cross-material RMSE 7.80 µm; tool-change requests with a 6 % margin on average. | **1.** Measurement-related uncertainty sits inside the model. No MSA, no structure, no ranking or decision-error analysis. Its 7.80 µm RMSE is in the range of the floors in lit-E §4. Crossref lists Bin Zhang first; CORE lists Katinas first. |
| denkena2023multivariate | Multivariate time series data of milling processes with varying tool wear and machine tools | 2023 | Data in Brief | [10.1016/j.dib.2023.109574](https://doi.org/10.1016/j.dib.2023.109574) | **milling** (9 end mills, 3 machines; Keyence VHX microscope) | FT (Europe PMC JATS) | States that VB measurement uncertainty "was determined to be about 5 µm" (method not given in the text read). VB is measured roughly every 40 runs and linearly interpolated in between. The authors warn that the label is an estimate, because of measurement and interpolation uncertainty. | **1.** A milling dataset that states a label uncertainty and warns about it. No structure, no consequence analysis. |
| segonds2013variability | Variability influence of machining context on tool tips wear estimation – application to dry turning of 42CrMo4 steel | 2013 | Int. J. Manuf. Res. | [10.1504/ijmr.2013.055244](https://doi.org/10.1504/ijmr.2013.055244) | **turning** | Abs (OpenAlex) | Sensitivity of wear-model predictions to uncertain parameters (tool grade, material grade), used for adaptive recalibration. | **0–1.** Parameter and context uncertainty, not label measurement error. |
| humpf2026framework | Framework for Industrial Wear Quantification Using Optical 3D Metrology | 2026 | Metrology 6(4):91 | [10.3390/metrology6040091](https://doi.org/10.3390/metrology6040091) | **stamping-die bending inserts** (not cutting) | FT-part (first 100k of 146k chars) | Type-1 repeatability on a three-sphere standard with repositioning (25 repeats; ranges 0.0071–0.0111 mm; Cg 2.39–2.62). A screening threshold is set from the repeatability range, and explicitly not offered as a validated wear limit. No GR&R with several operators. No ML. | **0.** A useful template for how to word a repeatability-based threshold. |
| brili2026dataset | Microscopic Dataset of Cutting Tool Flank Wear with Quantitative Measurements and Expert Labels | 2026 | Zenodo (DataCite) | [10.5281/zenodo.19239342](https://doi.org/10.5281/zenodo.19239342) | **turning** (ReadMe keywords; 104 inserts, 277 Andonstar AD409 images) | FT (ReadMe + CSV) | One VBmax and one area per insert. The ReadMe names one person for "wear measurements" and one expert usability class. No repeat or second reader. | **0.** A possible extra image source for a re-reading study (CC BY 4.0), but it carries no replicate labels. |
| kucharski2025multitask | Multi-Task Deep Learning for Surface Metrology | 2025 | Sensors 25(24):7471 | [10.3390/s25247471](https://doi.org/10.3390/s25247471) | surface metrology (Ra, Rz, RONt; multi-instrument) | Abs (Europe PMC) | Predicts surface parameters *and their reported standard uncertainties*, with conformal calibration. | **0–1.** Treats uncertainty as a target, not label error that changes rankings. It is the only roughness hit; W9 found no roughness label-noise ranking study. |
| toolspy2006trade | (trade article) ToolSpy machine-vision tool wear measurement, WZL RWTH Aachen | 2006 | quality-engineering.industrie.de, 4 Aug 2006 | no DOI | **milling** (peripheral cutting edges) | FT (web page) | Reports 8 µm measurement uncertainty for the vision system against 40 µm for a measuring microscope. It attributes the microscope figure mainly to the large operator influence. No n, design or operator count given; the original study was not found (W18). | **1.** The earliest located claim that operator influence dominates microscope VB uncertainty. Secondary, milling, unquantified design. It weakens "reader variation is unrecognised" but not the crossed-MSA claim. |
| obermair2008abrascan | Werkzeugverschleiß mobil messen und dokumentieren (Abrascan, Profactor) | 2008 | Werkstatt+Betrieb 5/2008, pp. 34–36 | no DOI | mixed (drills, milling inserts) | FT (PDF text) | States, without numbers, that handheld loupes with scales gave operator-dependent results. It warns that viewing-angle error distorts the result. About 2 µm/px. | **1** (qualitative only). |

### 3b. Cross-field precedents that pre-empt S-A's *mechanisms* as general ideas

| citekey | Title | Year | Venue | DOI | Field | Access | What it already establishes | Which S-A element it pre-empts | Score |
|---|---|---|---|---|---|---|---|---|---:|
| maierhein2018rankings | Why rankings of biomedical image analysis competitions should be interpreted with care | 2018 | Nat. Commun. | [10.1038/s41467-018-07619-7](https://doi.org/10.1038/s41467-018-07619-7) | medical image analysis | Abs | Algorithm rank is generally not robust to the test data, the ranking scheme or **the observers who made the reference annotations**. | Structure 1 → ranking reversal. **The general claim "reader-specific reference labels can reorder models" is published.** | **2** |
| northcutt2021pervasive | Pervasive Label Errors in Test Sets Destabilize Machine Learning Benchmarks | 2021 | NeurIPS Datasets & Benchmarks (arXiv) | [10.48550/arXiv.2103.14749](https://doi.org/10.48550/arXiv.2103.14749) (DataCite OK) | ML benchmarks (classification) | Abs (arXiv) | At least 3.3 % test-label errors on average across 10 benchmarks. On corrected ImageNet, ResNet-18 overtakes ResNet-50 if the mislabelled prevalence rises by 6 %. The abstract adds that lower-capacity models may be more useful when many labels are wrong. | Ranking reversal as a function of label-error level: **the general phenomenon and the "reversal vs error prevalence" curve exist** (classification, not regression). | **2** |
| castro2020causality | Causality matters in medical imaging | 2020 | Nat. Commun. | [10.1038/s41467-020-17478-w](https://doi.org/10.1038/s41467-020-17478-w) | medical imaging | FT (Europe PMC; the annotation-shift passage read) | Defines **annotation shift**: the same datum tends to be labelled differently in each domain, P_tr(Y\|X) ≠ P_te(Y\|X), for example different centres' grading policies or annotator expertise. Without assumptions on the mechanism it cannot be corrected. | Structure 3 → "apparent transfer failure" from condition-dependent label bias. **The concept is published.** S-A's novelty is the mechanism (deposits at low Vc) and the measurement, not the idea. | **2** |
| faber1997improved | Improved Prediction Error Estimates for Multivariate Calibration by Correcting for the Measurement Error in the Reference Values | 1997 | Appl. Spectrosc. | [10.1366/0003702971941061](https://doi.org/10.1366/0003702971941061) | chemometrics | Abs | Apparent prediction error against measured references is systematically larger than the true error, because the reference measurement error is unpredictable. That excess is wrongly blamed on the model. Proposes a correction. | Phase 3 logic (reported error vs reference floor) and the iid control arm: **textbook in chemometrics since the 1990s.** | **2** |
| difoggio1995misconceptions | Examination of Some Misconceptions about Near-Infrared Analysis | 1995 | Appl. Spectrosc. | [10.1366/0003702953963247](https://doi.org/10.1366/0003702953963247) | chemometrics | Abs | Argues against the belief that an NIR model can never beat its reference method, using real and synthetic spectra with simulated noise. | Same: the relationship between model error and reference error is an old topic. | **1** |
| jcgm2012conformity | JCGM 106:2012 Evaluation of measurement data – The role of measurement uncertainty in conformity assessment | 2012 | BIPM/JCGM (= ISO/IEC Guide 98-4) | no DOI | metrology standard | FT-part (title page, contents, introduction) | Formal framework for accept/reject decisions against tolerance limits under measurement uncertainty. Covers consumer's and producer's risks, specific and global risks, and guard bands (§§8–9). | Output "decision error at VB = 0.3 mm": **the risk calculation is standard metrology.** The open part is only the tool-wear inputs: stage-dependent u, reader bias and a time-evolving measurand. | **2** |
| reitsma2009imperfect | A review of solutions for diagnostic accuracy studies with an imperfect or missing reference standard | 2009 | J. Clin. Epidemiol. | [10.1016/j.jclinepi.2009.02.005](https://doi.org/10.1016/j.jclinepi.2009.02.005) | diagnostic accuracy | Meta (abstract elided) | Title-level only: an established literature on accuracy estimates with imperfect reference standards. Content not described. | General "imperfect reference" framing | 1 (title-level) |
| foody2010imperfect | Assessing the accuracy of land cover change with imperfect ground reference data | 2010 | Remote Sens. Environ. | [10.1016/j.rse.2010.05.003](https://doi.org/10.1016/j.rse.2010.05.003) | remote sensing | Meta (repository PDF 403) | Title-level only. Content not described. | Same | 1 (title-level) |

### 3c. Screened records re-examined for S-A (context, not re-reported)

- *(screened)* **xiang2026optical** (turning). The CORE abstract states flank-wear SDs between 2.2 and 12.5 µm, "mostly below" a 10 µm target (3 % of 300 µm). The repo card gives the six Tool-1 SDs in order of cutting length as 4.8, 6.1, 1.7, 2.2, 12.5 and 12.0 µm, with 3 repeats each (dof 2), on one tool. The measurand is **VBmax by chromatic confocal profiling, not microscope mean VB**. **This weakens S-A structure 2's premise.** The pattern is not monotone in wear: it is elevated early, lowest mid-life and highest late. It rests on dof 2 per point. It is a different instrument and measurand from S-A's.
- *(screened)* **daicu2022methodology** (turning). The maximum local difference between operators was 0.068 mm, but operator *averages* differed by at most 0.008 mm. Zone averaging shrinks reader effects about eightfold. **This strengthens rival R2** (total GRR on *mean* VB may be small relative to the decision range).
- *(screened, lit-E/lit-A)* holst2025segmentation (milling; MAE 30→12 µm with cleaning), bilal2024annotation (milling; annotator expertise vs mIoU), ting2026crosstool (milling; smoothed PHM labels), pan2026masklennet and seemann2026challenges (GRR missing): unchanged. None manipulates a measured error structure.

---

## 4. Verdict (scientific-critical-thinking)

### 4.1 What S-A claims, restated as testable units

- **Population:** carbide turning-insert corners, mean VB (ISO 3685 VB_B).
- **Exposure:** the measurement-system structure (reader, remount, repeat, instrument, wear stage, deposit flag).
- **Comparator:** iid label error of equal total variance.
- **Outcomes:**
  - (O1) probability of model-ranking reversal;
  - (O2) decision error at VB = 0.3 mm;
  - (O3) apparent cross-speed transfer failure.
- **Unit:** the corner for Phase 1; the simulated study for Phase 2.

### 4.2 What remains not located

| S-A element | Located anywhere? | Located for machining/TCM? | Located for turning mean VB? |
|---|---|---|---|
| S1 Reader-specific systematic bias (offset/slope vs consensus, crossed design) | Reader effect on *rankings* yes (Maier-Hein 2018, medical) | Reader variation stated (ToolSpy 2006 trade, milling, 40 µm; Bilal 2024 segmentation, milling) | Spread only (Daicu 2022: ≤8 µm between operator means). **Reader bias estimated against a reference in a crossed design: not located.** |
| S2 Wear-stage heteroscedasticity | General heteroscedastic measurement theory is textbook | — | Xiang 2026: VBmax, confocal, n=3, one tool, non-monotone. **A variance function of microscope mean VB vs wear stage: not located.** |
| S3 Deposit-linked condition-dependent bias | Annotation shift as a concept (Castro 2020) | Qualitative only (BUE "can hide" the land; etching to remove adhesion; Holst cleaning effect on automated-vs-manual MAE, milling) | **The size of deposit-induced VB bias, and its link to Vc: not located.** |
| O1 Ranking reversal from structured label error | **Yes, general** (Maier-Hein 2018; Northcutt 2021) | Split-induced reversal only (Zhang 2026 Zenodo, lit-A) | **Not located** |
| O2 Decision error at the replacement criterion | **Yes, method** (JCGM 106:2012 consumer/producer risk) | Model-side decision costs only (Huynh 2026, Raszka 2026, lit-A); Saidi 2026 ranks policies under unspecified measurement uncertainty | **Not located with a measured u(VB) structure** |
| O3 Transfer artefact from condition-dependent labels | **Yes, concept** (Castro 2020 annotation shift) | Not located | **Not located** |
| Phase 3 audit (reported error vs measured floor) | **Yes, general** (Faber 1997 correction; DiFoggio 1995) | Ting 2026 (milling, observational) | Tavares 2026 checklist content UNKNOWN (full text unread); otherwise **not located** |

### 4.3 Critical issues for S-A

1. **(Critical, novelty framing.)** Every mechanism in Phase 2 is already published as a general idea:
   - reference-annotator dependence of rankings (Maier-Hein);
   - label-error-driven model-selection flips (Northcutt);
   - annotation shift mimicking domain shift (Castro);
   - reference error inflating apparent error (Faber);
   - measurement-uncertainty decision risk at a limit (JCGM 106).

   A claim worded as "we show that structured label error can change rankings, decisions and apparent transfer" will be judged **not novel**. Reviewers from metrology, chemometrics or medical imaging will name these sources.
2. **(Critical, rigor.)** Several Phase-2 results follow analytically from the Phase-1 inputs, so a simulation "discovering" them is weak:
   - A constant reader offset b inflates MAE by about |b| when train and test readers differ.
   - Variance concentrated near 0.3 mm raises misclassification there, per JCGM 106 §9.
   - The iid equal-variance arm differs from the structured arm *by construction* whenever the structure is non-trivial.

   The simulation is only informative as a **calibrated magnitude check**: does the effect exceed decision-relevant thresholds at the *measured* sizes, and against real published model gaps? It is not a test of whether an effect exists.
3. **(Important, premise.)**
   - S2's premise rests on Xiang 2026, which measures a different measurand and instrument (VBmax, confocal), has dof 2 per point and is non-monotone.
   - S1's practical size on *mean* VB may be small: Daicu found ≤8 µm between operator means.
   - Rival R2 (total GRR small relative to the decision range) is therefore live, not a strawman. The pre-registered falsifier must be kept and taken seriously.
4. **(Important, scope.)** S3 conflates two things: deposits that *hide* the boundary (a label bias) and deposits that *change* real wear at low Vc (a true process difference). To attribute any "transfer failure" to labels, the design needs an exposed-boundary reference on the same corners after controlled cleaning or etching. Otherwise the transfer artefact is unidentifiable. Castro 2020 makes the same point: it cannot be corrected without assumptions on the mechanism.

### 4.4 Novelty claim that survives, worded precisely

> "To our knowledge, this is the first crossed measurement-system analysis of ISO 3685 mean flank wear (VB_B) on turning inserts. The design is readers × remounts × repeats × two instruments, with wear stage and visible built-up-edge/adhesion as stratifying factors. We report variance components with intervals, reader-specific bias against an exposed-boundary reference, a variance function of VB, and a deposit interaction. Using these *measured* inputs, we quantify how often published-size model differences in turning wear prediction would be reversed, how much the false-keep and false-replace risk at VB = 0.3 mm changes (computed with the JCGM 106 framework), and how much of an apparent low-speed transfer error is attributable to deposit-linked label bias. The general mechanisms are known from metrology, chemometrics and medical imaging (JCGM 106; Faber & Kowalski 1997; Maier-Hein et al. 2018; Northcutt et al. 2021; Castro et al. 2020). The contribution is their measured magnitude and practical consequence for turning tool-wear studies."

Strength of this claim: **moderate, defensible, domain-empirical.** It does **not** survive as a methodological or conceptual novelty. The Phase-1 MSA is the load-bearing contribution; Phase 2 is its consequence analysis. If Phase 1 finds %GRR below 10 % of the decision range and negligible structure, the paper reduces to a precision bound. Per `candidates-v2.md`, that is still useful but low-significance.

Recommended changes to S-A before preregistration:
1. Cite the five cross-field anchors as the *source* of the mechanisms.
2. Derive the expected effects analytically first and use simulation only to cover the non-analytic parts (model-dependent calibration slopes, finite-sample ranking noise).
3. Add an exposed-boundary reference (cleaned or etched re-reading of the same corners) so that S3 is identifiable.
4. Re-score at least one *real* published turning comparison, not only simulator histories.
5. Pre-specify the minimum decision-relevant effect (for example, a ranking-reversal probability above 0.2 at the median published model gap).

### 4.5 Coverage limits

- OpenAlex keyword search was unavailable (daily budget). Semantic Scholar was usable for single DOIs only. Google Scholar, Scopus, Web of Science, IEEE Xplore and CNKI were not searched. Chinese and German literature was reached only through WebSearch, so recall there is low.
- Full texts **not read**: Gültekin 2026 (closed; Springer 503), García-Pérez 2023 (closed), Tavares 2026 (OA, but blocked by a bot challenge, which was not bypassed), Saidi 2026, Zhang 2018, Segonds 2013 (abstracts only), and the remaining 46k characters of Humpf 2026. JCGM 106 was read only to the introduction and contents.
- No patent search was run for this angle. MSA/GR&R of tool wear in industrial quality manuals (AIAG-style internal studies) would not be indexed anyway.
- Absence statements mean "not located in the sources and queries above", not proof that no such work exists. The 2026 cluster (Saidi/Nouioua group; Gültekin) is moving fast in exactly this space. Re-run W1, W4, CR20 and CR21 before submission.

---

## Provenance

- **DOI verification:** all 17 DOIs above resolved on Crossref or DataCite, with title, first author and year checked. They were converted with `citation-management/scripts/doi_to_bibtex.py` (17/17). Discrepancies:
  - zhang2018robust: the Crossref first author is Bin Zhang, while CORE lists Katinas first.
  - saidi2026jointoptimisation: the Crossref first author is Riadh Saidi, while CORE lists Yallese first.

  The scratch BibTeX is at `C:\Users\HP\AppData\Local\Temp\claude\s\602293843539\scratchpad\attackSA\attackSA.bib`. It was not added to `refs/library.bib`.
- **Not used as evidence (Snip only):**
  - Gültekin's integrity findings and keywords;
  - García-Pérez's accuracy, MCC and rhombic-insert failure;
  - Schwarz 2026's remark that target uncertainty is "hypothetically comparable" to RMSE (see lit-A; still Snip);
  - Kamratowski 2025's single-operator re-measurement deviation of 5 µm or less;
  - Hirsch 2026's remark that labelling is subjective;
  - an unverified "ISO 3685 accuracy 0.1 mm" mention;
  - Chinese-language percentage agreements.
- **Process tags:**
  - **turning:** gultekin2026trustworthy (inferred from its dataset), garciaperez2023insitu, saidi2026jointoptimisation, zhang2018robust, segonds2013variability, brili2026dataset (ReadMe keyword);
  - **milling:** denkena2023multivariate, toolspy2006trade;
  - **mixed:** obermair2008abrascan;
  - **non-machining:** humpf2026framework and the 3b records.

  None of the milling or non-machining evidence is presented as turning evidence.
