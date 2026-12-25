# Lit-A · Evaluation protocols and label quality in tool condition monitoring

**Skills invoked:** `paper-lookup` (search and retrieval, K-Dense), `citation-management` (DOI verification and BibTeX through `doi_to_bibtex.py`, 42/42 DOIs converted), `scientific-critical-thinking` (used for §4 and §5). I read the repository's `$lit-search` procedure (`.agents/skills/lit-search/SKILL.md`) and followed it. I did not change `SOURCES.md`, `search-log.md` or `refs/library.bib`, because this task allows a new file only.

**Date:** 25 December 2026. **Round type:** exploratory, not a formal PRISMA round. **Angle:** split design and leakage, how wear labels are produced, label noise and sparse inspections, VB measurement uncertainty, uncertainty quantification (UQ) under changed cutting conditions, and benchmark audits.

**Provenance rules applied.**
- Every DOI was resolved on Crossref, or on DataCite for Zenodo and arXiv DOIs. I checked title, first author and year against the record.
- "Access" says what I actually read.
- "Repository description" means the Zenodo record text only. I did not run any code.
- No numbers appear in this file unless I read them in the stated source.
- Records already listed in `already-screened.txt` are not re-reported. They appear as context only, marked *(screened)*.

**Retrieval limits, which affect completeness.**
- The OpenAlex search budget ran out after 17 searches (HTTP 429). Later lookups used OpenAlex DOI lookups, which are free, plus Crossref.
- Semantic Scholar keyword search returned HTTP 429 without a key. A batch lookup worked but returned no abstracts for Elsevier or Springer records.
- Springer full-text links returned HTTP 503.
- The Politecnico di Milano repository returned HTTP 403.
- The RWTH repository served a bot challenge. I did not bypass it.

---

## 1. Query log

Hits are the total the engine reported. Crossref totals are relevance-ranked over the whole index, so only the top 20 were screened. For web searches, the hit count is the number of results displayed. "Kept" counts new records that passed title or abstract screening for this angle.

| # | Query (exact) | Database / filter | Date | Hits | Screened | Kept (new) |
|---|---|---|---|---:|---:|---:|
| Q01 | `tool wear data leakage cross-validation` | OpenAlex `search`, from 2018 | 2026-12-25 | 30,951 | 25 | 4 (balla2026, turin2026, smakova2026review, fattahi2026) |
| Q02 | `tool wear leave-one-tool-out validation` | OpenAlex, from 2018 | 2026-12-25 | 106,937 | 20 | 3 (ozdamarosman2026, ting2026, zhang2026) |
| Q03 | `PHM 2010 tool wear benchmark critique evaluation` | OpenAlex, from 2018 | 2026-12-25 | 42 | 20 | 1 (pana2026) |
| Q04 | `tool wear prediction conformal prediction` | OpenAlex, no date filter | 2026-12-25 | 42,039 | 20 | 5 (javanmardi2023, raszka2026, huynh2026, gultekin2026†, kim2023mdn) |
| Q05 | `tool wear label noise` | OpenAlex, from 2018 | 2026-12-25 | 90,757 | 20 | 1† (redjaimia2026) |
| Q06 | `flank wear measurement uncertainty machine learning labels` | OpenAlex, from 2018 | 2026-12-25 | 883 | 20 | 0 |
| Q07 | `tool wear interpolation labels inspection intervals` | OpenAlex, from 2018 | 2026-12-25 | 2,637 | 20 | 0 ("wear" matched "wearable") |
| Q08 | filter `title_and_abstract.search:"tool wear" uncertainty quantification cutting conditions` | OpenAlex, from 2018 | 2026-12-25 | 11 | 11 | 0 (two already screened) |
| Q09 | filter `title_and_abstract.search:"tool wear" "cross-validation" leakage` | OpenAlex, from 2018 | 2026-12-25 | 12 | 12 | 0 (duplicates only) |
| Q10 | `"tool wear" AND ("leave-one-out" OR "leave one tool out" OR "cross-tool") AND validation` | OpenAlex, from 2018 | 2026-12-25 | 280 | 25 | 1 (bernini2024) |
| Q11 | `"tool wear" AND (conformal OR "prediction interval" OR "Monte Carlo dropout" OR Bayesian) AND turning` | OpenAlex, from 2018 | 2026-12-25 | 2,116 | 30 | 1† (pimenov2022) |
| Q12 | `"PHM 2010" OR "PHM2010" tool wear generalization cutter cross-validation` | OpenAlex, from 2018 | 2026-12-25 | 240 | 25 | 0 |
| Q13 | `"tool wear" AND ("noisy labels" OR "label noise" OR "pseudo-labels" OR "weak labels" OR "weakly supervised")` | OpenAlex, from 2018 | 2026-12-25 | 340 | 25 | 1† (sun2024pseudolabels) |
| Q14 | `"tool wear" AND turning AND ("unseen cutting conditions" OR "new cutting conditions" OR "different cutting conditions") AND ("Gaussian process" OR uncertainty OR "domain adaptation")` | OpenAlex, from 2018 | 2026-12-25 | 296 | 25 | 0 (Colantonio already screened) |
| Q15–Q17 | Known-item title lookups: Shen 2020; von Hahn 2022 *Machines*; "computational reproducibility PHM" | OpenAlex | 2026-12-25 | n/a | 5 each | 3 (shen2020†, vonhahn2022bestpractices, vonhahn2022reproducibility) |
| Q18–Q20 | Three title lookups | OpenAlex | 2026-12-25 | **HTTP 429** | 0 | 0, redone in C03–C05 |
| S01 | `tool wear label noise inspection interval interpolation flank wear` | Semantic Scholar search | 2026-12-25 | **HTTP 429** | 0 | 0 |
| C01 | `tool wear monitoring uncertainty quantification varying cutting conditions turning` | Crossref `query.bibliographic`, from 2018 | 2026-12-25 | 1,394,123 | 20 | 2† (pang2026, nguyen2026physicsgp) |
| C02 | `flank wear measurement uncertainty repeatability tool wear labels` | Crossref, from 2018 | 2026-12-25 | 723,015 | 20 | 2 (alhadeff2019; lu2026†) |
| C03–C05 | Title lookups from web leads (Kim AEI; Li Procedia CIRP; Hirsch JIM) | Crossref, from 2024 | 2026-12-25 | n/a | 3–6 each | 2 (li2024; kim2026uda†) |
| C06–C09 | Published versions of the Zenodo-linked manuscripts (Raszka, Özdamar, Zhang, Balla) | Crossref, from 2025 | 2026-12-25 | n/a | 3–6 each | 0. **No published version found** |
| C10 | `tool flank wear measurement machine vision agreement microscope repeatability reproducibility operators` | Crossref, from 2015 | 2026-12-25 | 52,863 | 20 | 0 |
| C11 | `tool wear state classification threshold definition labels sensitivity class boundaries` | Crossref, from 2018 | 2026-12-25 | 35,028 | 20 | 2 (karandikar2019; patel2025†) |
| A1 | `abs:"tool wear" AND (abs:leakage OR abs:"cross-validation" OR abs:conformal OR abs:uncertainty)` | arXiv API | 2026-12-25 | 1 | 1 | 0 |
| A2 | `abs:"tool condition monitoring" AND (abs:benchmark OR abs:reproducib OR abs:label)` | arXiv API | 2026-12-25 | 2 | 2 | 0 |
| W1 | `tool wear prediction data leakage random split versus grouped cutter split PHM2010 overestimated accuracy` | WebSearch (extended) | 2026-12-25 | 10 | 10 | 0 new (led to Ting preprint) |
| W2 | `"What Does a Random Split Leak in Tool-Wear" RUL future recency identity` | WebSearch | 2026-12-25 | 10 | 10 | 0. Manuscript not indexed |
| W3 | `flank wear measurement repeatability inter-observer variability VB microscope uncertainty ISO 3685 machine learning labels` | WebSearch (extended) | 2026-12-25 | 10 | 10 | 0. No inter-observer VB study found |
| W4 | `conformal prediction tool wear turning flank wear prediction intervals coverage unseen cutting conditions` | WebSearch (extended) | 2026-12-25 | 9 | 9 | 0 new (gultekin2026 duplicate) |
| W5 | `turning tool wear estimation leave-one-condition-out cross-validation unseen cutting speed feed generalization machine learning flank wear` | WebSearch (extended) | 2026-12-25 | 9 | 9 | 2 (schwarz2026; shen2020† duplicate) |
| W6 | `NASA milling dataset flank wear measured irregularly interpolated labels effect on tool wear model evaluation` | WebSearch | 2026-12-25 | 10 | 10 | 0 |
| W7 | `"tool wear" deep learning "label noise" OR "noisy labels" robustness experiment injected noise flank wear regression` | WebSearch (extended) | 2026-12-25 | 9 | 9 | 1 (li2024; kim2026uda† duplicate). **No injected-noise wear study found** |
| W8 | `weighted conformal prediction covariate shift machining tool wear new cutting conditions coverage drop` | WebSearch | 2026-12-25 | 10 | 10 | 1 (tibshirani2019). **No machining hit** |
| W9 | `turning insert flank wear machine learning "leave-one-insert-out" OR "leave-one-tool-out" OR "grouped cross-validation" random k-fold comparison optimistic` | WebSearch (extended) | 2026-12-25 | 10 | 10 | 0 new |
| W10 | Bernini et al. title plus `turning particle filter flank wear` | WebSearch | 2026-12-25 | 10 | 10 | Process lead only. Full text 403 |
| W11 | Gültekin title plus `turning dataset conformal` | WebSearch | 2026-12-25 | 10 | 10 | 1 (ahangar2026). Gültekin not retrievable |

† Metadata only. These records are listed in §2b, not §2a.

**Citation snowballing.** I used OpenAlex `referenced_works` and `filter=cites:` on the three most relevant seeds. A local title regex kept wear, tool, machining, leakage, cross-validation, conformal, uncertainty, label and reproducibility terms.

| Seed | References retrieved / listed | Citing works retrieved / listed | New records kept |
|---|---:|---:|---|
| smakova2026review (W7225144244) | 81 / 82 | 8 / 8 | smakova2026protocol, smakova2026faatf, kaufman2012leakage |
| ting2026crosstool (W7214338942) | 45 / 47 | 0 / 0 | sun2020wiener†, cheng2026domaingen, martinezarellano2019imaging |
| vonhahn2022bestpractices (W4313404444) | 41 / 41 | 36 / 39 | park2026expertlabels, vonhahn2022reproducibility. Turin and Smakova arrived again as duplicates |

I looked up roberts2017crossvalidation as a known seminal item by DOI.

---

## 2a. New records (abstract or better read)

**Access key.**
- **FT:** full text read. Either I read the PDF text directly, or I read it through a WebFetch extraction of the publisher HTML, as stated in the row.
- **Abs:** abstract only.
- **Desc:** Zenodo repository description only.

| citekey | Full title | Year | Venue | DOI | Process | Access | Verified key finding | Relevance to our turning study |
|---|---|---|---|---|---|---|---|---|
| smakova2026protocol | Does the Validation Protocol Change the Conclusions? A Multi-Dataset Study of Leakage-Safe Evaluation and Conformal Uncertainty for Small Machining Datasets | 2026 | Information | 10.3390/info17121231 | **turning** (D1: hard turning 51CrV4, targets Ra and HV30, *not wear*) + **milling** (D2: NASA face milling, VB; D3: wax milling, binary condition) | FT (publisher HTML via WebFetch, first 100k of 115k characters) | On NASA milling VB, row-wise cross-validation underestimated new-tool error by 25–30%. Leave-one-condition-out (LOCO) raised VB error by 4–11% relative to grouped CV for four of five models. Row-wise conformal intervals covered 81% of VB runs but only 44% of complete tool lives. Grouped row-level calibration gave 92% marginal and 75% whole-life coverage. Cluster-level calibration gave 94% simultaneous coverage, with intervals 2.1 mm wide on average. For turning roughness, row-wise intervals covered 73% against a 90% target. Conformal intervals were evaluated only under leave-one-group-out, **not under LOCO**. | **Strongest prior art** for comparing split designs and grouped conformal calibration. Its VB evidence is milling. Its turning evidence is roughness and hardness. |
| smakova2026review | Machine Learning on Small Experimental Datasets in Manufacturing: A Review of Data Leakage, Grouped Validation, and Uncertainty Quantification | 2026 | Information | 10.3390/info17111095 | other (manufacturing, general) | Abs | Taxonomy of leakage pathways. Compares row-wise, grouped, blocked, nested and bootstrap validation. A simulation shows that row-wise CV underestimates new-specimen error more as within-specimen correlation grows, while grouped CV stays close. Reviews conformal prediction for grouped data and gives a reporting checklist. | Method citation for grouped validation and conformal prediction on grouped data |
| smakova2026faatf | FA-ATF: Leakage-Safe Factorial-Aware Multi-Output Learning for Small Hierarchical Experimental Data | 2026 | Computers | 10.3390/computers15110828 | **turning** (51CrV4. Targets Ra and HV30, not wear) | Abs | 81 section-level observations from 27 specimens. Specimen-grouped nested CV with 9 outer and 4 inner folds. Best mean NRMSE was 0.3773, but multiplicity-corrected paired tests did not establish superiority. | Turning precedent for grouped nested CV, on a different target |
| ting2026crosstool | Cross-tool wear prediction with limited labeled tools: baseline calibration and validation-set-free model selection | 2026 | Int J Adv Manuf Technol | 10.1007/s00170-026-19630-0 (read via preprint v2, 10.21203/rs.3.rs-11151884/v2) | **milling** (PHM 2010) | FT of the **Research Square v2 preprint**, not the published version | With two training tools, tool-grouped CV selected a nearly unregularized model. It collapsed on the held-out tool (R² −27), while a validation-free rule gave 0.885. Full leave-one-tool-out (LOTO) gave R² 0.8935 and 0.8743 on two folds and −0.607 on the third. A no-signal mean-curve baseline reached 38–41 µm RMSE in accelerated wear, against 9–10 µm for the sensor model. The paper reports that **released PHM 2010 wear labels are a smoothed series**: none of 2,826 successive transitions decreases, and residual SD is 0.003–0.24 µm, which it says is two to three orders of magnitude below optical repeatability. It states that most PHM 2010 work reports only the C1+C4→C6 split. | Benchmark label audit, split fragility and a no-signal baseline. These are direct design templates. |
| zhang2026randomsplit | Replication package for: What Does a Random Split Leak in Tool-Wear RUL? A Three-Way Decomposition into Future, Recency, and Identity | 2026 | Zenodo (dataset v1.1.0) | 10.5281/zenodo.24818866 (DataCite. Resolves to version 10.5281/zenodo.24852847) | **milling** (PHM 2010) | Desc | The description decomposes within-tool random-split optimism into future, recency and identity components. ExtraTrees had late-stage RMSE 0.78 under the leaky split but ranked sixth under LOTO (33.25). XGBoost was best under LOTO (15.40). Shuffling same-tool RUL labels raised ExtraTrees late RMSE to 82.27. | Direct precedent that the split reverses model ranking on PHM 2010. Associated manuscript not located (UNKNOWN). |
| ozdamarosman2026protocol | ozdamarosman/tool-wear-channel-importance: v2.0 – Validation protocol comparison (IJPHM submission) | 2026 | Zenodo (software) | 10.5281/zenodo.24492924 | **milling** (dataset UNKNOWN) | Desc | Evaluates the same GBR under LOTO, pooled random 5-fold and within-tool random 5-fold splits, with tool-wise normalization and VB_avg checks. The accompanying manuscript, "Sensor Channel Importance and Sensor Reduction … Effect of the Validation Protocol", was not found on Crossref. | Further precedent for split comparison in milling. The creator appears only as a GitHub handle, so the author name is UNKNOWN. |
| balla2026leakagefree | Leakage-free tool-wear benchmark (NASA milling): code | 2026 | Zenodo (software) | 10.5281/zenodo.23558267 | **milling** (NASA/UC Berkeley) | Desc | Random-forest comparison of current, vibration and acoustic-emission features against a **no-sensor baseline**, under leave-one-case-out and cross-material validation, with bootstrap confidence intervals and Wilcoxon tests. Results not read. | Precedent for a no-sensor baseline under grouped and cross-material splits |
| turin2026leakagesafe | A Leakage-Safe, Interpretable Machine Learning Baseline for CNC Tool Wear Classification: Reproducibility Lessons from the UC Berkeley Milling Dataset | 2026 | Research Square (preprint) | 10.21203/rs.3.rs-11364337/v1 | **milling** | FT (preprint PDF) | Grouped split by case. The majority-class baseline scored 63.2% and logistic regression 89.5%. Random forest scored 84.2% on 38 cuts from 4 unseen cases. One corrupted cut (case 2, run 1) had sensor statistics far outside the range of the rest. A derived three-class wear label (healthy, degraded, failed) was merged into a binary label. | Evidence that derived benchmark copies carry artifacts and relabelled targets |
| huynh2026conformal | Reliability-aware tool-life prediction in CNC milling using current-vibration feature fusion and conformal prediction | 2026 | Diagnostyka 27(4) | 10.29354/diag/244148 | **milling** | FT (publisher PDF) | Public dataset of 968 cycles from 14 tools, with LOTO. Random forest on current plus vibration features reached mean RMSE 0.194 on normalized RUL. Quantile-forest conformal intervals covered 0.880 at the 90% level and 0.945 at 95%, with mean width 0.649. Lower-bound warnings cut false-safe rate from 0.285 to 0.003 but raised false-alarm rate from 0.239 to 0.697. The authors say LOTO does not establish cycle-level exchangeability, so they do not assert a finite-sample guarantee. | Conformal intervals under tool holdout under-cover, in milling. Includes a decision-cost view. |
| raszka2026conformal | Conformally calibrated, cost-aware tool replacement: data and code for high-speed milling of hardened steel | 2026 | Zenodo (software) | 10.5281/zenodo.23543551 | **milling** (PHM 2010 c1, c4, c6) | Desc | LOTO, conformal bounds, replacement policies and a cost model on 945 cuts. The article "From tool-wear prediction to replacement decisions…" was not found on Crossref. | Conformal plus decision precedent at fixed conditions. Numbers not read. |
| javanmardi2023conformal | Conformal Prediction Intervals for Remaining Useful Lifetime Estimation | 2023 | Int J Prognostics and Health Management | 10.36001/ijphm.2023.v14i2.3417 | other (turbofan, C-MAPSS) | Abs | Studies three conformal algorithms that wrap CNN and gradient-boosting RUL predictors. The abstract notes that coverage holds only under mild assumptions. | Seminal PHM use of conformal prediction. Not machining. |
| tibshirani2019covariate | Conformal Prediction Under Covariate Shift | 2019 | arXiv preprint (venue of the published version not verified here) | 10.48550/arXiv.1904.06019 | method | Abs | Weighted conformal prediction gives distribution-free intervals when training and test covariate distributions differ. It needs the likelihood ratio to be known, or estimated accurately from many unlabelled test covariates. | Candidate method for held-out-speed coverage. It assumes P(Y\|X) is unchanged. |
| kapoor2023leakage | Leakage and the reproducibility crisis in machine-learning-based science | 2023 | Patterns | 10.1016/j.patter.2023.100804 | other | Abs | Leakage found in 17 fields, affecting 294 papers. Proposes a taxonomy of eight leakage types and model info sheets. | Seminal leakage taxonomy |
| kaufman2012leakage | Leakage in data mining: Formulation, detection, and avoidance (Crossref registers the title without the subtitle) | 2012 | ACM Trans Knowl Discov Data | 10.1145/2382577.2382579 | other | Abs | Formal definition of leakage, learn-predict separation, and detection when the modeller has no control over data collection. | Seminal |
| roberts2017crossvalidation | Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure | 2017 | Ecography | 10.1111/ecog.02881 | other | Abs | Random CV on structured data seriously underestimates predictive error. Block CV helps, but blocking can force extrapolation. Deliberate blocking in predictor space suits extrapolation goals. | Justifies leave-one-speed-out as a test of extrapolation |
| vonhahn2022bestpractices | Machine Learning in CNC Machining: Best Practices | 2022 | Machines | 10.3390/machines10121233 | industrial CNC roughing inserts (**process not stated**) + **milling** (UC Berkeley) | FT (publisher HTML via WebFetch, first 100k of 125k characters) | Industrial labels came from **operator tool-change records**: the 15 cuts before a wear-related change were labelled failed. Data were split by case to avoid leakage. Missing UC Berkeley VB values were **interpolated** between measured cuts. Industrial random forest reached TPR 90.3% and TNR 98.3% (abstract). The authors note that operators change tools at different thresholds. | Operator-derived and interpolated labels in a widely used pipeline |
| vonhahn2022reproducibility | Computational Reproducibility Within Prognostics and Health Management | 2022 | arXiv | 10.48550/arXiv.2205.15489 | other (PHM) | Abs | Text mining of more than 300 PHM articles found fewer than 1% shared code and data. Introduces PyPHM. | Reproducibility audit baseline |
| pana2026reporting | From Signals to Remaining Useful Life: Multimodal Sensor Fusion for Fault Diagnosis and Prognostics—Methods, Pitfalls, and Reporting Standards | 2026 | Sensors | 10.3390/s26123661 | other | Abs | Review proposing a minimum disclosure set that includes leakage controls, uncertainty calibration and fault ground truth. The abstract is partly written in the future tense ("We will conduct…"). | Reporting checklist |
| schwarz2026wavelet | Machine learning-based tool wear prediction in turning using decorrelated wavelet features | 2026 | Int J Adv Manuf Technol | 10.1007/s00170-026-19660-8 | **turning** | Abs (OA PDF returned HTTP 503 at retrieval) | The target is the **projected flank-wear area in pixels** of a segmented microscope image, not VB. Datasets: 79 runs with 8 tools and 472 runs with 36 tools. Repeated tool-wise holdout gave a best mean RMSE of 4,955 pixels. The authors state the results concern unseen cutting edges, **not unseen cutting conditions**. | Turning evidence that both the label definition and the split scope are open |
| bernini2024hybrid | Hybrid prognostics to estimate cutting inserts remaining useful life based on direct wear observation | 2024 | Mech Syst Signal Process | 10.1016/j.ymssp.2024.111163 | **UNKNOWN**. A web-search summary says turning, but I could not open the full text (HTTP 403) | Abs | A particle filter adapts MLP or cubic wear curves to online flank-wear measurements. It estimates RUL with a probability density. It was trained on one run-to-failure and validated on four run-to-failures **at other cutting conditions**. | Probabilistic RUL under changed conditions from direct VB. Coverage not reported in the abstract. |
| kim2023mdn | A multi-domain mixture density network for tool wear prediction under multiple machining conditions | 2023 | Int J Prod Res | 10.1080/00207543.2023.2289076 | **milling** | Abs | Bayesian feature extractor with adversarial domain-invariance training and a mixture-density predictor that gives probabilistic wear. Best MAE 2.1748 and RMSE 5.6422 (units not stated in the abstract). | Probabilistic multi-condition model. Calibration and coverage not reported in the abstract. |
| kim2023bayesian | Bayesian-based uncertainty-aware tool-wear prediction model in end-milling process of titanium alloy | 2023 | Applied Soft Computing | 10.1016/j.asoc.2023.110922 | **milling** | Abs | Variational-inference Bayesian multiscale CNN trained on three cutting conditions. Outperformed deterministic and probabilistic comparators. | Bayesian UQ comparator for milling |
| park2026expertlabels | Grouped cross-validation and inter-sensor agreement analysis of expert labels in an open milling anomaly dataset | 2026 | Research Square (preprint) | 10.21203/rs.3.rs-11145072/v1 | **milling** (anomaly labels, not wear) | Abs | 1,498 labelled paths from 34 runs, with three pre-specified predictions, one of which held. AUC fell by 0.002 for accelerometer models and 0.033 for MTConnect models from unseen runs to unseen tool families. The share of microphone clipping alone ranked the labels with AUC 0.985. | Expert labels can be confounded with a signal artifact. A pre-registered split comparison is a template. |
| martinezarellano2019imaging | Tool wear classification using time series imaging and deep learning | 2019 | Int J Adv Manuf Technol | 10.1007/s00170-019-04090-6 | **milling** (PHM 2010, per ting2026. The abstract does not name the dataset) | Abs | Signal imaging plus a CNN classified wear with accuracy above 90% in some cases. ting2026 credits it as the first account of cross-tool heterogeneity on PHM 2010 (secondary source). | Early PHM 2010 cross-tool evidence |
| fattahi2026microdrilling | AI-Driven Tool Wear Prediction Under Severe Data Scarcity with SHAP-Guided Feature Selection and Fold-Safe Augmentation: A Case Study of Titanium Microdrilling | 2026 | Machines | 10.3390/machines14020196 | **drilling** (micro) | Abs | 18 observations, VBmax 4–13 µm. Leave-one-out CV was primary, with augmentation kept inside training folds ("fold-safe"). XGBoost reached LOOCV R² 0.89. Externally validated on two tools under identical conditions. | Augmentation leakage control. Tiny n. |
| karandikar2019shopfloor | Machine learning classification for tool life modeling using production shop-floor tool wear data | 2019 | Procedia Manufacturing | 10.1016/j.promfg.2019.06.192 | other (generic machining, **simulated** data) | Abs | Worn and not-worn shop-floor labels simulated from a known tool-life curve versus speed. SVM and logistic models recovered the curve. Accuracy rose with the number of training points. | Shop-floor binary labels as a weak target |
| alhadeff2019protocol | Protocol for tool wear measurement in micro-milling | 2019 | Wear | 10.1016/j.wear.2018.11.018 | **milling** (micro) | Abs | Says strict ISO criteria are impractical for micro-milling and proposes a measurement and reporting protocol, with wear curves for brass, titanium and Hastelloy. | Precedent for a wear-measurement protocol. Gives no uncertainty values in the abstract. |
| li2024cuttingconditions | Deep Learning Based Tool Wear Estimation Considering Cutting Conditions | 2024 | Procedia CIRP | 10.1016/j.procir.2024.10.067 | **milling** | Abs | CNN with cutting conditions as extra inputs. Evaluated transfer to new fixed or variable cutting parameters. Outperformed models that omit the conditions. | Milling evidence of zero-shot transfer to new conditions, without UQ |
| cheng2026domaingen | Rational invariance constrained weighted adversarial domain generalization model for tool wear monitoring under unseen machining conditions | 2026 | Meas Sci Technol | 10.1088/1361-6501/ae8928 | UNKNOWN (two tool-wear datasets) | Abs | Domain generalization with no data from the target condition. Average accuracy 87.29% over eight tasks. ting2026 notes that it treats wear as a classification task. | Unseen-condition classification. No interval coverage. |
| ahangar2026bias | Trustworthy Multimodal Tool-Wear Prediction: Bias Auditing, Lifecycle Mitigation, and Data-Intrinsic Limits | 2026 | Preprints.org | 10.20944/preprints202608.0160.v1 | UNKNOWN (MATWI dataset. Process not confirmed) | Abs | Fusion MAE was 30.9 µm overall, but 85.5 µm in the worn region, where the model under-predicts. A residual gap of 69–127 µm persisted across six regressor families. The authors attribute it to sparse sampling of the high-wear regime. | The density of labels in the high-wear regime is itself a limit. Supports stage-stratified scoring. |

## 2b. Pending records (metadata only. Methods and results must not be described until read)

| citekey | Title | Year | Venue | DOI | Process | Why it matters / risk |
|---|---|---|---|---|---|---|
| gultekin2026trustworthy | Trustworthy Tool Flank Wear Prediction: An Integrity-Aware and Uncertainty-Calibrated Machine-Learning Framework | 2026 | J Mater Eng Perform | 10.1007/s11665-026-15718-6 | UNKNOWN | **Highest residual novelty risk** for the UQ question. No abstract was available from Crossref, OpenAlex or Semantic Scholar. A web summary mentioned global 90% interval coverage, but I could not verify it, so it is not used. |
| sun2020wiener | Non-linear Wiener process–based cutting tool remaining useful life prediction considering measurement variability | 2020 | Int J Adv Manuf Technol | 10.1007/s00170-020-05264-3 | UNKNOWN | Models wear-measurement variability inside a degradation model. Retrieve legally. |
| sun2024pseudolabels | A New Semi-supervised Tool-wear Monitoring Method using Unreliable Pseudo-Labels | 2024 | Measurement | 10.1016/j.measurement.2023.113991 | UNKNOWN | Concerns label reliability. **Discrepancy:** Semantic Scholar lists this DOI under a different title ("On-line Milling Tool Wear Monitoring Under Practical Machining Conditions"). Crossref was used. |
| redjaimia2026labelconstruction | Wavelet-based multi-branch deep learning for tool wear monitoring with physics-informed label construction | 2026 | Int J Adv Manuf Technol | 10.1007/s00170-026-17636-2 | milling (PHM 2010, per ting2026) | Physics-informed health-indicator label as a substitute target |
| shen2020multicondition | Predicting tool wear size across multi-cutting conditions using advanced machine learning techniques | 2020 | J Intell Manuf | 10.1007/s10845-020-01625-7 | UNKNOWN | A web snippet suggests a hold-out-one-condition design. Only the Semantic Scholar TLDR was available. |
| kim2026uda | Robust tool wear prediction under novel operating conditions via physics-guided unsupervised domain adaptation | 2026 (online 2025-09-24) | Adv Eng Informatics | 10.1016/j.aei.2025.103883 | UNKNOWN | Novel-condition transfer |
| patel2025reliablelabels | Tool Wear State Recognition in CNC Milling using Reliable Labels, Robust Domain Features, and Lightweight AI Models | 2025 | J Intell Manuf | 10.1007/s10845-025-02633-1 | milling (from title) | Label reliability for wear-state classes |
| pimenov2022critical | Artificial intelligence systems for tool condition monitoring in machining: analysis and critical review | 2022 | J Intell Manuf | 10.1007/s10845-022-01923-2 | mixed | Highly cited critical review. Check what it says about evaluation practice. |
| pang2026bayesian | Bayesian-deep-learning-based model with uncertainty quantification for cutting tool wear prediction | 2026 | J Mech Sci Technol | 10.1007/s12206-026-0306-x | UNKNOWN | UQ comparator |
| nguyen2026physicsgp | Physics-guided Gaussian process with uncertainty-driven online updates for accurate tool wear monitoring | 2026 | Wear | 10.1016/j.wear.2026.206992 | UNKNOWN | GP UQ with online updates. Distinct from the screened nguyen2026sparse. |
| lu2026wearrate | Data-Driven Learning of Condition-Dependent Flank Wear-Rate Dynamics for Wear Prediction | 2026 | Wear | 10.1016/j.wear.2026.207263 | UNKNOWN | Condition-dependent wear rate. Possibly relevant to held-out speeds. |

**DOI verification.**
- All 42 DOIs above resolved through doi.org content negotiation using `citation-management/scripts/doi_to_bibtex.py` (42/42).
- Title, first author and year matched Crossref for 36 records and DataCite for 6 (4 Zenodo, 2 arXiv).
- Discrepancies:
  - Kaufman's subtitle is missing on Crossref.
  - kim2026uda carries issue year 2026 on Crossref but an online date of 2025 on OpenAlex.
  - huynh2026conformal is registered with family name "Huynh", but the paper's own running header cites "Linh HC, Dang NTH", so the name order is UNKNOWN.
  - The Zhang and Raszka Zenodo DOIs resolve to newer version records.
- The BibTeX was generated in a temporary scratch file: `C:\Users\HP\AppData\Local\Temp\claude\s\602293843539\scratchpad\lit\lit-A.bib`. It was not added to `refs/library.bib`.

---

## 3. Gaps and limitations the authors state themselves

- **smakova2026protocol:**
  - There are few independent units (16 tool lives, 18 experiments), so one group can shift coverage or balanced accuracy by several points.
  - Cluster-level VB intervals were driven by the single worst-predicted tool.
  - No independent new-experiment dataset was available.
  - Only three datasets were analysed, and the effect sizes may not transfer to other processes.
  - The turning factors were fully crossed without replication, so grouped CV necessarily predicts unseen factor combinations.
  - The conditional ICC is not a test for leakage.
- **ting2026crosstool (preprint v2):**
  - One dataset, three labelled tools and fixed cutting conditions.
  - All numbers are single-fold estimates, because three tools cannot support a confidence interval.
  - The authors describe the labels as smoothed, so absolute errors "would likely be larger against raw per-pass readings."
  - Future work: a joint cross-condition and cross-tool study, prediction uncertainty instead of point estimates, and a reliable label-free indicator that a tool has left the training support. The distance-based alarm they tested failed.
- **huynh2026conformal:**
  - Empirical coverage falls below nominal.
  - LOTO does not establish cycle-level exchangeability, so the finite-sample guarantee is not asserted.
  - Interval width (64.9% of the normalized scale) limits replacement timing.
  - The warning comparison does not separate the contribution of conformal calibration from that of the underlying quantile interval.
- **turin2026leakagesafe:** 16 cases from one machine with a narrow range of conditions. Merging degraded and failed labels discards early-warning information.
- **vonhahn2022bestpractices:**
  - Operators change tools at different thresholds, and metals and dimensions vary.
  - Both datasets are small.
  - Random forest and gradient boosting may overfit and show high variance.
  - For about 79 additional tool-failure cases no data were recorded.
- **schwarz2026wavelet (abstract):** The results concern generalization to unseen cutting edges, not to unseen cutting conditions.
- **fattahi2026microdrilling (abstract):** Broader validation across additional tools and cutting conditions is needed.
- **park2026expertlabels (abstract):**
  - A post hoc jackknife leaves the size of the MTConnect drop unresolved.
  - Clipping alone ranks the expert labels, so the authors recommend splitting by run and reporting a clipping baseline.
- **ahangar2026bias (abstract):** The bias is data-intrinsic, coming from sparse high-wear sampling. The remedy is balanced data collection, not algorithmic correction.
- **tibshirani2019covariate (abstract):** Validity needs a known likelihood ratio, or one estimated accurately from many unlabelled test covariates.
- **roberts2017crossvalidation (abstract):** Blocking can induce extrapolation and overestimate interpolation error. The blocking strategy must match the modelling goal.
- **alhadeff2019protocol (abstract):** Strict ISO criteria are impractical for micro-tools.
- **bernini2024hybrid, kim2023mdn, kim2023bayesian, li2024cuttingconditions, javanmardi2023conformal:** The abstracts state no limitations. Full text is needed.

---

## 4. Evidence against novelty

I appraised each candidate contribution by asking two questions. What exactly was shown, and on which process, target and independent unit? Does it pre-empt our claim, narrow it, or leave it open? Evidence of absence is reported as *not found in the sources searched*, not as proof that no such work exists.

### 4a. Label quality as a controlled variable (sparse inspections, interpolation, VB noise)

| Source | What it shows | Process | Pre-empts? |
|---|---|---|---|
| ting2026crosstool | Audits PHM 2010 labels: the released VB series is smoothed, with no decreases in 2,826 transitions. It argues that absolute errors are understated as a result. | milling | **Narrows the claim.** Label quality is already identified as an evaluation confound on the main milling benchmark. The audit is observational. The authors do not manipulate label quality. |
| zhang2026randomsplit (Desc) | Uses label shuffling within tools as a negative control. | milling | Partially. It is a permutation control, not graded label noise. |
| vonhahn2022bestpractices | Uses interpolated VB and operator-change labels in a published pipeline. | milling / UNKNOWN | No. It documents the practice without testing its effect. |
| ahangar2026bias (Abs) | Sparse sampling of the high-wear regime creates a model-independent error floor. | UNKNOWN | Narrows the claim. Label density is shown to matter, but it is not varied as a factor. |
| *(screened)* nguyen2026sparse, pusmajurado2026fewshot, wan2026interval, peng2026weak | Sparse measurements in milling. Sparse inspections in turning. Withheld inspections in a preprint. Physics-guided weak labels in milling. | mixed | Already in the repository ledger. Pusma Jurado works under sparse turning inspections but does not vary sparsity as a factor (per the existing card). |
| sun2020wiener (metadata) | Models measurement variability in RUL. | UNKNOWN | **Unresolved**. Read before claiming priority. |

**Verdict:** I found no study, in turning or milling, that thins the inspection schedule or adds calibrated VB measurement noise as a controlled factor and then reports the effect on held-out error, model ranking or interval coverage. The idea that labels are imperfect and that this matters is no longer novel. A manipulated-factor design in turning with measured repeatability remains open within the searched corpus. Repository experiment `label-thinning-gain` already pursues part of this, so check it for overlap.

### 4b. Conformal or UQ coverage on held-out cutting conditions in turning

| Source | What it shows | Process | Pre-empts? |
|---|---|---|---|
| smakova2026protocol | Grouped and cluster-level conformal coverage on held-out tools. LOCO is used only for point error. | milling (VB) | **Narrows the claim strongly.** Grouped calibration and whole-life coverage are established. Held-out-condition coverage was not tested, and not in turning. |
| huynh2026conformal | Conformal coverage under LOTO: 0.880 at 90%. | milling | Narrows the claim. Under-coverage under tool shift is already shown. |
| raszka2026conformal (Desc) | Conformal bounds plus replacement cost under LOTO on PHM 2010. | milling | Narrows the decision-cost angle. Conditions are fixed. |
| *(screened)* pusmajurado2026fewshot | Tool-grouped cross-conformal bands in Swiss-type turning, with 90–95% empirical coverage according to the existing card (`cards/pusmajurado2026fewshot.md`). The design is a 3 × 3 × 2 factorial with **one test per condition**. | **turning** | **Closest turning threat.** Holding out one tool there also holds out one *condition combination*, but every speed level remains in training. A whole speed level is not held out. |
| *(screened)* colantonio2024bootstrap | Bootstrap confidence intervals with test tools drawn from a variable-speed group. | **turning** | Partial. Not conformal. Empirical coverage under held-out speed is UNKNOWN in the card. |
| bernini2024hybrid | Particle-filter RUL density validated on four run-to-failures at other cutting conditions. | UNKNOWN (likely turning, unverified) | Partial. Probabilistic RUL from direct VB under changed conditions. Interval coverage was not reported in the abstract. |
| *(screened)* namboodri2026processaware, kim2024smartphone | Bayesian and uncertainty-aware turning models. Namboodri used leave-one-insert-out. | **turning** | Partial. Neither is verified as reporting coverage under held-out speed. |
| gultekin2026trustworthy (metadata) | "Uncertainty-calibrated" flank-wear prediction. | UNKNOWN | **Unresolved. Must be read.** |
| tibshirani2019covariate | Theory for coverage under covariate shift. | method | Supplies the method. Does not pre-empt an application. |

**Verdict:** Coverage under a held-out tool is established in milling and partly in turning (Pusma Jurado). Coverage of conformal or other UQ intervals when a **whole cutting-speed level or condition** is held out in turning was not found. That includes checks of the weighted or covariate-shift variants and of simultaneous whole-trajectory coverage. Two caveats limit any novelty claim. First, Gültekin 2026 is unread. Second, Pusma Jurado's factorial design already tests unseen condition *combinations*. Any claim must therefore be "whole-level holdout", not "unseen conditions" in general.

### 4c. Comparing split designs on the same turning data

| Source | What it shows | Process | Pre-empts? |
|---|---|---|---|
| smakova2026protocol | Row-wise, grouped, leave-one-group-out, nested and LOCO compared on the same data. Row-wise CV changes model ranking. | **turning (Ra, HV30)**, milling (VB) | **Largely pre-empts** the generic claim. Split comparison is published, including on a turning dataset, though not for wear. |
| zhang2026randomsplit (Desc) | Decomposes random-split leakage. The split reverses model ranking. | milling | Pre-empts the claim that the split reverses ranking for PHM 2010. |
| ozdamarosman2026protocol, balla2026leakagefree (Desc) | LOTO compared with random splits. No-sensor baseline. | milling | Further milling precedent. |
| turin2026leakagesafe, vonhahn2022bestpractices | Grouped-by-case splits on UC Berkeley data. | milling | Practice, not comparison. |
| schwarz2026wavelet | Tool-wise holdout only, with an explicit statement that unseen conditions were not tested. | **turning** | No. It confirms that LOCO in turning remains open. |
| *(screened)* wang2026csakansformer, debarrena2023brnn, pusmajurado2026fewshot | Whole-tool validation in turning. | **turning** | Practice exists. A side-by-side comparison on turning VB was not found. |

**Verdict:** Comparing split designs as a contribution in its own right is **no longer novel**. Smakova 2026 did it on turning, for roughness and hardness, and several 2026 deposits did it in milling. This matches the existing note in `novelty.md` that a split-integrity check alone is a limited contribution. Applying it to turning VB would at most be an incremental replication. It is defensible only as a *control* inside a larger design, not as the headline.

**Overall risk of bias in this appraisal.**
- Recency: most of the closest prior work is from October–December 2026, and much of it is Zenodo deposits or preprints whose peer-review status is UNKNOWN.
- Search limits: the OpenAlex and Semantic Scholar rate limits capped recall, and Springer and Elsevier abstracts were often unavailable.
- Confirmation bias: I searched specifically for disconfirming precedent, and §4a–4c lists every partial threat I found rather than only clear misses.

---

## 5. Three most open gaps (INFERENCE, my assessment, not author statements)

> UNCERTAIN: These follow from the absence of a match in the sources searched (§1) and from author-stated limits (§3). A literature-wide priority claim needs a further full-text check of gultekin2026trustworthy, sun2020wiener and shen2020multicondition, plus at least one more database with a key.

1. **Interval coverage when a whole cutting-speed level is held out in turning, scored per independent insert.**
   - Smakova 2026 shows that the unit of calibration decides coverage, but only under tool holdout. Huynh 2026 shows under-coverage under tool shift. Pusma Jurado holds out condition combinations, not levels.
   - The open test is whether split, grouped, cluster-level and covariate-shift-weighted conformal intervals keep nominal coverage, per inspection and simultaneously per insert, when one Vc level is absent from training.
   - Comparators: a no-signal wear-curve baseline (ting2026, balla2026) and a time-exposure baseline.
   - A negative result, where coverage fails under level holdout, would still be informative.

2. **Label quality as a manipulated factor, separated into its training effect and its scoring effect.**
   - Prior work identifies smoothed or interpolated labels (ting2026, vonhahn2022) and sparse high-wear sampling (ahangar2026) as problems, but does not vary them.
   - A defensible design would thin inspections, interpolate, and inject noise sized from measured VB repeatability. It would then report the effect on held-out error and coverage separately for two cases:
     - (i) noisy or interpolated *training* targets;
     - (ii) scoring against interpolated rather than measured *test* targets.
   - Case (ii) sets an evaluation floor that most papers do not report. Check for overlap with repository experiment `label-thinning-gain`.

3. **Separating condition effects from edge effects in turning evaluation designs.**
   - Turning datasets often have one test per condition (Pusma Jurado), so LOTO, LOCO and leave-one-insert-out are confounded. schwarz2026 limits its claim to unseen edges in the abstract. A web-search snippet said that partner edges of a held-out insert can remain in training, but I did not verify this because the full text was blocked. Treat it as UNVERIFIED.
   - The gap is a replicated design, with two or more independent inserts per condition, where the three holdouts can be estimated separately on the same VB data. Each should carry the clipping, no-signal and exposure baselines that recent milling audits require (park2026, ting2026, balla2026).
   - This is weaker as a headline than gaps 1 and 2. It is a necessary control for both.
