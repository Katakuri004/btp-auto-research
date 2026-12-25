**Skills invoked:** `paper-lookup` (K-Dense; Crossref, DataCite, Zenodo, OpenAlex single-DOI, Semantic Scholar single-DOI, OpenCitations, Europe PMC full-text search and JATS via `jats_to_text.py`, CORE v3, plus `openalex_abstract.py`), `citation-management` (K-Dense; `doi_to_bibtex.py` on all 14 new DOIs, 14/14 converted, title, first author and year checked against Crossref or DataCite), `scientific-critical-thinking` (K-Dense; used for §4, the verdict). Patent searches ran on DEPATISnet (DPMA). No repo file other than this one was edited. Nothing was committed.

# Attack on S-A2 · Is the revised measurement-system candidate already done?

**25 December 2026 · Campaign 2026-12-25 · Adversarial novelty review of S-A2** (`RESEARCH-LOG.md`, "Revised S-A (S-A2)"). The brief was to find prior work that pre-empts S-A2, not to defend it. Records already reported in `attack-S-A.md` or `lit-E-metrology.md` are not re-reported. They appear only as context, marked *(screened)*. This covers Northcutt 2021, Castro 2020, Maier-Hein 2018, Faber 1997, JCGM 106, Daicu 2022, Xiang 2026, Holst 2025, Saidi 2026, Denkena 2023, Pan 2026, Seemann 2026, Bilal 2024, Gültekin 2026, García-Pérez 2023, Tavares 2026, Brili 2026 and the Nouioua dataset.

**S-A2 components under attack.** All four concern **turning** inserts.
- **(i)** A crossed MSA of mean VB: readers × remounts × repeats × two instruments, stratified by wear stage and visible deposits.
- **(ii)** A cleaned-edge reference: VB on the same corner before and after removing adhered material or BUE, to measure the label bias deposits cause.
- **(iii)** Several readers re-measure the published VB labels of a public turning image dataset. This isolates the reader component and re-scores a published model comparison.
- **(iv)** When these structures change ML rankings, VB = 0.3 mm replacement decisions and cross-speed transfer conclusions.

**Access tags** (as in attack-S-A):
- **FT**: full text read (legal OA copy).
- **FT-part**: part of a legal full text read.
- **FT-fetch**: a legal full text read through WebFetch's model-extracted summary. Quotes from it are close paraphrases, not verified verbatim.
- **Abs**: abstract read.
- **Meta**: metadata only.
- **Snip**: a search-engine summary only, never used as evidence of what a work did.
- **Pat-text**: DEPATISnet abstract plus a keyword search of the searchable text; MT means machine translation.

---

## 1. Query log

Every call was made on 2026-12-25 with the generic client `btp-lit-agent/1.0`, and no personal data went into any query. OpenAlex *search* and Semantic Scholar search were not used, because both budgets were exhausted. Single-DOI lookups on both still worked. Google Patents was not used, because it blocks bots, and no circumvention was tried.

### 1a. WebSearch (W) and Crossref (CR)

| # | Database | Query (abridged where marked …) | Hits | Screened | Kept |
|---|---|---|---:|---:|---|
| W1 | WebSearch ext. | `flank wear measured before and after etching adhered aluminium removed NaOH insert built-up edge VB comparison` | 9 | 9 | deng2020comprehensive (lead) |
| W2 | WebSearch ext. | `"adhered" titanium layer removed hydrofluoric acid etch carbide insert flank wear measurement turning Ti-6Al-4V` | 9 | 9 | saketi2019experimental (lead) |
| W3 | WebSearch ext. | `cleaning cutting insert before wear measurement effect on flank wear value "measurement error" adhesion workpiece material` | 9 | 9 | latifzada2013estimation |
| W4 | WebSearch ext. | `"before and after etching" flank wear insert machining adhered workpiece material wear land width` | 9 | 9 | seidahmed2017investigation; hoier2019effect |
| W5–W6 | WebSearch ext. | `tool wear "etched" "unetched" flank wear land measurement difference turning …`; `built-up edge removal ultrasonic cleaning insert flank wear measurement accuracy turning aluminium …` | 9; 9 | 18 | 0 |
| W7 | WebSearch ext. | `Veldhuis Alicona "BUE volume" "wear volume" etching method …` | 10 | 10 | seidahmed2017investigation confirmed |
| W8–W9 | WebSearch | `"NaOH" solution remove adhered aluminum insert before measuring flank wear …`; `"apparent flank wear" OR "true flank wear" adhered material …` | 10; 9 | 19 | 0 (forum posts only) |
| W10–W13 | WebSearch | inter-annotator or re-annotation of tool-wear image datasets; `"Telecentric Flank Wear Image Dataset" OR "qrtk-hj33"`; `"Microscopic Dataset of Cutting Tool Flank Wear" Brili OR Ghavi …`; `tool wear segmentation dataset "annotators" agreement Dice …` | 9; 10; 10; 10 | 39 | 0 citing works for either dataset; schibsdat2026extradrey (lead) |
| W14 | WebSearch ext. | `PHM 2010 milling dataset wear labels measurement error inconsistent ground truth re-examined …` | 10 | 10 | 0 |
| W15–W16 | WebSearch ext. | patent: `flank wear width … reference unworn edge measurement uncertainty operator independent`; `"tool wear" measurement "removing" adhered material OR "built-up edge" before imaging cleaning …` | 10; 9 | 19 | US4845763A, DE102012106139B4, EP2901221A1 (leads); fernandes2026tool |
| W17 | WebSearch ext. | `interlaboratory comparison tool wear measurement flank wear round robin … CIRP cooperative work …` | 10 | 10 | 0 |
| W18 | WebSearch ext. | `ISO 3685 Annex flank wear measurement procedure "built-up edge" OR "adhering" cleaning … magnification …` | 9 | 9 | ISO 3685 preview (lead) |
| W19–W20 | WebSearch | `round robin test cutting edge radius measurement laboratories … CIRP`; German `Ringversuch Verschleißmessung … Verschleißmarkenbreite …` | 10; 10 | 20 | franke2009burr (analogue) |
| W21–W23 | WebSearch ext. | `2026 flank wear measurement "variance components" operator repositioning …`; `"gauge R&R" OR "GRR" OR "measurement system analysis" "tool wear" image-based … 2025 2026`; `flank wear measurement uncertainty budget GUM type A type B …` | 10; 9; 9 | 28 | loizou2015automated; pusmajurado2026physics; ivester2002accelerated (leads) |
| W24–W27 | WebSearch | follow-ups on Ivester/NIST AMM, Loizou (×2) and older turning vision gauge studies | 10; 17; 10; 9 | 46 | Loizou abstract (Snip) |
| W28–W30 | WebSearch ext. | patent: label noise in wear training data; reference artefact or uncertainty in B23Q17/09; Chinese `刀具 后刀面磨损量 测量 粘结物 积屑瘤 去除 …` | 10; 10; 9 | 29 | 0 |
| W31–W32 | WebSearch | `ExtraDrey dataset TUHH …`; `tool wear public dataset labels re-measured OR relabeled OR "re-annotated" …` | 10; 9 | 19 | ExtraDrey details |
| W33–W35 | WebSearch ext. | Nouioua/Yallese 2026 uncertainty-aware decisions; replacement decisions under measurement uncertainty with guard bands; cross-speed transfer failure from BUE or label bias | 9; 10; 9 | 28 | 0 new |
| W36–W37 | WebSearch ext. | `tool condition monitoring benchmark model ranking sensitivity to wear label measurement error re-scoring published models …`; `flank wear 2026 "feed" correlation drops injected errors …` | 9; 9 | 18 | toolwearaudit2026; wan2026cutter; Gültekin details *(screened)* |
| W38–W41 | WebSearch | `"cleaned" "uncleaned" cutting tool wear measurement …`; `"after removing the built-up edge" OR …`; `adhered workpiece material "flank wear" measurement overestimation percent etching …`; Deng 2020 NaOH etching | 9; 10; 9; 10 | 38 | hoier2018study |
| W42–W44 | WebSearch | `"R&R" study tool wear measurement microscope operators "%GRR" …`; `flank wear measurements perturbed "Gaussian noise" Monte Carlo …`; ISO 8688-1 preview | 9; 9; 10 | 28 | 0 (one bicycle-chain GR&R, an analogue only) |
| CR1 | Crossref, from 2026-01-01 | `telecentric flank wear turning inserts segmentation VB measurement instance segmentation` | 26,627 | 15 | 0 (no Nouioua TIM article) |
| CR2 | Crossref `query.author`, from 2026-06-01 | `Nouioua` | 37 | 37 | nouioua2026energy (context) |
| CR3 | Crossref, ISSN 1557-9662 (IEEE TIM), from 2025-06-01 | `flank wear tool measurement` | 2,917 | 25 | 0. **TIM-26-02081 is not yet published or indexed.** |
| CR4–CR6 | Crossref title lookups | Loizou 2015; Ivester 2002; Pusma Jurado 2026 | — | 3 each | resolved |
| CR7–CR9 | Crossref | `CIRP cooperative work tool life testing turning results laboratories`; `interlaboratory comparison tool wear measurement`; `round robin tool life test machinability laboratories scatter flank wear` | 4.5M; 2.5M; 35k | 15; 15; 12 | 0 (dental and bearing round robins only) |
| CR10–CR12 | Crossref title and single-DOI lookups | Deng 2020; Franke 2009; Hoier 2018; Fernandes 2026; Nouioua 2026; Namboodri 2026; Schibsdat ZWF 2026; Wan 2026 | — | — | resolved |

### 1b. Other databases

| # | Database | Query / identifier | Result |
|---|---|---|---|
| D1 | DataCite + Zenodo API | 10.5281/zenodo.19239342 (Brili); concept 19239341 | One version (v1, 2026-03-26). 658 downloads. DataCite citationCount 0. ReadMe and CSV read (§3c). |
| D2 | DataCite | 10.21227/qrtk-hj33 (Nouioua) | Created 2026-07-24. citationCount 0. No related identifiers. |
| D3 | DataCite | 10.15480/882.17237 (ExtraDrey) | IsSupplementTo 10.1515/zwf-2026-1068. Licence Public Domain Mark 1.0. |
| D4 | OpenAlex + Semantic Scholar, single DOI | Loizou 2015; Ivester 2002; Deng 2020 | Loizou: abstract elided by the publisher on both. Ivester: abstract read (OpenAlex). Deng: no abstract. |
| D5 | OpenCitations v2 | citations of Daicu 2022 (10.3390/sym14030469) | 20 citing works; 9 titles resolved. None reports reader × remount components. |
| EP1 | Europe PMC full text | `"flank wear" AND ("etching" OR "etched") AND ("adhered" OR "built-up edge") AND ("before etching" OR "after etching")` | 5 hits, 5 screened → saketi2019experimental |
| EP2 | Europe PMC full text | `"flank wear" AND ("operators" OR "observers" OR "annotators" OR "readers") AND ("repeatability" OR "reproducibility" OR "intraclass" OR "ICC" OR "Bland-Altman")` | 16 hits, 16 screened. Magalhães 2026 was checked in full text: it concerns experiment repeats only. 0 kept. |
| EP3 | Europe PMC full text | `"tool wear" AND ("re-annotated" OR "re-annotation" OR "relabeled" OR "relabelled" OR "inter-annotator" OR "interrater" OR "inter-rater")` | 7 hits, 7 screened, 0 kept |
| CO1–CO3 | CORE v3 search | etching, MSA and BUE-bias Boolean queries | **Failed.** Phrase operators were ignored: 3,536 generic hits for two different queries. Treated as no search, not as absence. |
| P1 | DEPATISnet expert | `AB=(("flank wear" ODER "wear width" ODER "wear land" ODER "wear mark" ODER "wear band") UND ("measurement error" ODER … ODER subjective))` | 2 hits, 2 screened. 0 kept. |
| P2 | DEPATISnet | `BI=(("tool wear" ODER "flank wear" ODER "cutting edge wear") UND ("measurement error" ODER … ODER "human error"))` | 1,000 (cap). About the first 75 titles were screened; the query is noisy and covers descriptions. 0 kept. |
| P3 | DEPATISnet | `CL=(("flank wear" ODER "wear width" ODER "wear land" ODER "wear band" ODER "wear mark") UND ("measurement error" ODER "measurement uncertainty" ODER repeatability ODER "different operators" ODER operator ODER manual ODER human))` | 35 hits, 35 screened. 0 kept (Citizen WO2023167059A1 is force-based). |
| P4 | DEPATISnet | `CPC=(B23Q17/0904 ODER B23Q17/2457 ODER B23Q17/248 ODER B23Q17/2409 ODER B23Q17/09 ODER B23Q17/0995) UND BI=(wear UND ("built up edge" ODER adhered ODER … ODER dirt) UND (image ODER camera ODER microscope ODER optical))` | 302 hits; 117 titles screened. Makino WO2026168285A1 read. |
| P5 | DEPATISnet | `BI=(… UND (label ODER … ODER annotation) UND ("label noise" ODER … ODER "label uncertainty"))` | 7 hits, 7 screened, 0 kept |
| P6 | DEPATISnet | `BI=(Verschleißmarkenbreite ODER Verschleissmarkenbreite) UND BI=(Messfehler ODER Messunsicherheit ODER Bediener ODER Reinigung ODER Aufschmierung ODER Aufbauschneide ODER Anhaftung)` | 26 hits, 26 screened. Siemens EP3970113B1 read. |
| P7 | DEPATISnet | `BI=((…) UND (etching ODER … ODER "chemical cleaning") UND (adhered ODER … ODER deposits) UND (measuring ODER …))` | 1,000 (cap). 77 titles screened. CN121981975A read. |
| P8 | DEPATISnet | `BI=((…) UND ("individual differences" ODER … ODER "different workers") UND (image ODER microscope ODER visual))` | 1,000 (cap). About the first 55 titles screened. 0 kept. |
| P9 | DEPATISnet records | DE102012106139B4; US4845763A; EP2901221A1; CN121981975A; WO2026168285A1; EP3970113B1; WO2023167059A1 | Bibliographic data plus a keyword search of the text (§3b). The EP2901221A1 abstract and text were empty in DEPATISnet. |
| S1 | iTeh standard previews | ISO 3685:1993 sample; ISO 8688-1:1989 sample | ISO 3685 was read to §8.2. **§8.3 "Tool wear measurements" is not in the preview.** ISO 8688-1 was read to §7.3. **§7.5 and §9.5 are not in the preview.** |

Full texts obtained legally: the Latifzada 2013 thesis (DiVA PDF, read through `pdftotext`); Hoier 2018 and the Hoier 2019 PhD thesis (Chalmers repository); Saketi 2019 (Europe PMC JATS); Seid Ahmed 2017 and Pusma Jurado 2026 (MDPI HTML through WebFetch); the Brili ReadMe and CSV (Zenodo; the 87 MB images.zip was **not** downloaded); the toolwear-benchmark-audit README (GitHub). Blocked or failed: ScienceDirect (403) for Loizou 2015; academia.edu (403) for Deng 2020; preprints.org (Akamai) for Wan 2026, where the abstract was read on Crossref instead.

---

## 2. Threatening records (new)

Overlap scale: 0 none; 1 touches one ingredient; 2 pre-empts the component conceptually or in another process; 3 same process, same structure, same output. The overlap column scores each S-A2 component (i)–(iv).

### 2a. Literature

| citekey | Title (short) | Year | Venue | DOI / id | Process | Access | Exact overlap | (i) | (ii) | (iii) | (iv) |
|---|---|---|---|---|---|---|---|:-:|:-:|:-:|:-:|
| **pusmajurado2026physics** | Physics-Informed Few-Shot Flank-Wear Prediction from Sparse Inspections in Swiss-Type Turning of Stainless Steel | 2026 | Machines 14(11):1378 | [10.3390/machines14111378](https://doi.org/10.3390/machines14111378) | **turning** (Swiss-type; 1.4571; Keyence VHX-7000, insert removed and manually repositioned) | FT-fetch (§§2.3, 3.4, 5.3–5.4; 100k of 148k characters) | Perturbs VBmax readings with **iid Gaussian noise, SD 5 or 10 µm, 100 Monte Carlo repeats**. It asks which method advantages survive: some are robust, and the advantage over population references is not. It says method differences at two inspections are comparable to its approximately 10 µm repeatability, which it *estimates without a repeat design* and then calls "not quantified" (an internal contradiction). It has one run per condition and recommends three repeated VBmax readings in future. | 1 | 0 | 0 | **2** |
| **loizou2015automated** | Automated wear characterization for broaching tools based on machine vision systems | 2015 | J. Manuf. Syst. 37:558–563 | [10.1016/j.jmsy.2015.04.005](https://doi.org/10.1016/j.jmsy.2015.04.005) | **broaching** (hexagonal linear broach) | Snip (abstract sentences in search summaries; the publisher elided the abstract on OpenAlex and S2; ScienceDirect 403) | Snip only: an MSA of a vision-based wear-*area* measurement "considering different levels of tool wear and different operators", reporting a "very low" measurement-system variance component. A further Snip says it criticises an earlier turning study for ignoring wear levels and operators. | **2** | 0 | 0 | 0 |
| latifzada2013estimation | Estimation of flank wear growth on coated inserts (MSc thesis, Uppsala Univ.; sponsor AB Sandvik Coromant) | 2013 | DiVA diva2:665068 | no DOI ([PDF](https://uu.diva-portal.org/smash/get/diva2:665068/FULLTEXT01.pdf)) | **turning** (orthogonal; Ovako 825B; Ti(C,N)/Al₂O₃/TiN-coated inserts; Vc 150–250 m/min) | FT | Says adhesion-related measurement errors "can represent a significant portion" of the measured VB. Estimates the inherent VB uncertainty at about ±10 µm without a design. Says a clearer result needs etching and **re-measuring VB**, and that this was not possible within the project. The before/after comparison is proposed, not done. | 1 | 1 | 0 | 0 |
| seidahmed2017investigation | Investigation of Coated Cutting Tool Performance during Machining of Super Duplex Stainless Steels through 3D Wear Evaluations | 2017 | Coatings 7(8):127 | [10.3390/coatings7080127](https://doi.org/10.3390/coatings7080127) | **turning** (SDSS roughing, Vc 120 m/min, f 0.3 mm/rev, ap 1 mm) | FT-fetch | Measures **total wear volume and BUE volume on the same edge before and after HCl etching** with Alicona focus variation, with values only in Fig. 6. VB was measured with a Keyence VHX-5000 to 0.3 mm (ISO 3685). **VB before and after etching is not compared.** No repeatability for the 3D measure. | 0 | 1 | 0 | 0 |
| hoier2018study | Study of flank wear topography and surface-deformation of cemented carbide tools after turning Alloy 718 | 2018 | Procedia CIRP 77:537–540 | [10.1016/j.procir.2018.08.239](https://doi.org/10.1016/j.procir.2018.08.239) | **turning** (TCMW 16T304 uncoated WC-Co; Alloy 718; Vc 30 m/min) | FT (Chalmers repository) | The same flank land is imaged by SEM before and after diluted-HCl etching. Thin adhered layers obscure the wear topography, so removal is "necessary to reveal the true wear topography". VB is reported once (185 µm), with no before/after VB. | 0 | 1 | 0 | 0 |
| saketi2019experimental | Experimental Study of Wear Mechanisms of Cemented Carbide in the Turning of Ti6Al4V | 2019 | Materials 12(17):2822 | [10.3390/ma12172822](https://doi.org/10.3390/ma12172822) | **turning** (uncoated H13A, Ti6Al4V) | FT-part (JATS; methods and keyword passages) | Inserts were etched in 40 % HF for 20 min *before all* wear measurements "to exclude the influence from adhered work material". It is evidence that pre-measurement etching is routine in some labs, with no quantified effect on VB. | 0 | 1 | 0 | 0 |
| fernandes2026tool | Tool wear analysis of customized cermet cutting inserts turning beta titanium alloy | 2026 | Int. J. Adv. Manuf. Technol. (online 15 Dec 2026) | [10.1007/s00170-026-19707-w](https://doi.org/10.1007/s00170-026-19707-w) | **turning** (Ti-15Mo; WC-Co, NbC and Ti(C,N) cermets) | Abs (Crossref) | Gives flank wear plus a 3D volume of adhered material against removed volume. The amount of adhesion "did not directly determine tool failure". It quantifies the deposit, not its bias on VB. | 0 | 1 | 0 | 0 |
| deng2020comprehensive | A comprehensive study on flank wear progression of PCD micro-tool during micro end-milling of SiCp/Al composites | 2020 | Wear 456–457:203291 | [10.1016/j.wear.2020.203291](https://doi.org/10.1016/j.wear.2020.203291) | **milling** (micro, PCD) | Snip | Snip only: NaOH etching after each pass to expose the land, and wear "more serious with more etching cycles". If true, **repeated cleaning alters the measurand**, a design threat to (ii) (see §4.3). | 0 | 1 | 0 | 0 |
| ivester2002accelerated | Accelerated wear tests for the Assessment of Machining Models calibration data (NIST AMM) | 2002 | Mach. Sci. Technol. 6(3):487–494 | [10.1081/mst-120016286](https://doi.org/10.1081/mst-120016286) | AMM turning tests (process detail UNKNOWN from the abstract) | Abs (OpenAlex) | The abstract says the sources of uncertainty in the wear measurements "are discussed". Snip only: an expanded uncertainty of ±3.5 µm for land width by optical microscope. An early metrology-grade uncertainty statement, but not a crossed MSA. | 1 | 0 | 0 | 0 |
| toolwearaudit2026 | "Is the Value of Sensor Signals in Tool-Wear Prediction Overstated? A Protocol, Label-Granularity and Baseline Audit" (IEEE TIM submission; reproducibility repo) | 2026 (v1.2, 13 Sep 2026) | GitHub `gaibuhui/toolwear-benchmark-audit` (MIT) | no DOI | **milling** + bearings (NASA milling, PHM 2010 via Katulu Uniwear, a Mendeley milling set, CWRU) | FT-fetch (README only) | Audits **public** corpora and re-scores **published** comparisons. A zero-sensor regression (R² 0.927) beats two published deep models (0.9069–0.9105). Forward-filling labels changes persistence MAE 5.5× (0.204 → 1.110 µm). Persistence MAE spans 0.047–77.8 µm by labelling scheme. It addresses **label granularity and resampling, not reader, remount or deposit error.** Unreviewed. | 0 | 0 | 1 | 1 |
| schibsdat2026sensorvergleich | Sensorvergleich zur ML-Verschleißprognose beim Drehen | 2026 | ZWF 121(5):385–390 | [10.1515/zwf-2026-1068](https://doi.org/10.1515/zwf-2026-1068) | **turning** (C45+N, X5CrNi18-10) | Abs (Crossref) | A *published* sensor ranking on a *public* turning dataset (ExtraDrey). Forces: MAE 9.68 µm (R² 0.93). Structure-borne sound, temperature and vibration: about 15 µm. Workpiece surface: 23.47 µm. The gaps of about 5 µm are comparable to the remount SD of about 2–12 µm (Xiang 2026) and the ≈ 8 µm between reader means (Daicu 2022) collected in lit-E §4. No label-uncertainty analysis in the abstract. | 0 | 0 | 0 | 0 (target, not threat) |
| schibsdat2026extradrey | Tool Wear Experiment Dataset … Longitudinal Turning (ExtraDrey) | 2026 | TUHH (DataCite) | [10.15480/882.17237](https://doi.org/10.15480/882.17237) | **turning** | Meta + DataCite description | A fractional-factorial process plan, so **several Vc**. Flank, rake and edge microscope images at 150× (some at 100×). Focus-variation heightmaps. VB_Max comes "through a machine vision programm". Masks for selected images; an Adhesion class appears in LabelDefinition.txt (Snip). Public domain. | 0 | 0 | 0 | 0 (resource) |
| wan2026cutter | Cutter Flank-Wear Estimation Between Inspections Using Measured Wear Changes and Sensor Signals | 2026 | Preprints.org (not peer reviewed) | [10.20944/preprints202611.2487.v1](https://doi.org/10.20944/preprints202611.2487.v1) | **turning** (hard turning, 28 runs, measured after every cut) | Abs (Crossref) | Held-out-condition RMSE: 4.4 µm (sensors) vs 4.6–4.8 µm (trained on assumed wear) vs 6.1 µm (no sensors). These **method gaps of 0.2–1.7 µm** are well below any located VB repeatability. No label-error analysis in the abstract. | 0 | 0 | 0 | 0 (target) |
| hoier2019effect | The effect of workpiece material and its microstructure on tool wear in metal cutting (PhD thesis, Chalmers; ISBN 978-91-7905-141-9) | 2019 | Chalmers | no DOI | **turning** | FT-part (§5.5.3) | A two-step protocol: characterise with adhered layers present, then etch (1:1 HCl at about 75 °C) for SEM. No before/after VB comparison was found in the section read. | 0 | 1 | 0 | 0 |
| franke2009burr | Burr Measurement: A Round Robin Test Comparing Different Methods | 2009 | In *Burrs – Analysis, Control and Removal*, Springer, 167–178 | [10.1007/978-3-642-00568-8_18](https://doi.org/10.1007/978-3-642-00568-8_18) | burr metrology (CIRP burr working group, per Snip) | Meta | The nearest located machining-metrology **round robin**, for burrs, not wear. A secondary source (LinkedIn) also mentions an IFW Hannover 2008 edge-radius round robin. A PTB report says edge-radius methods showed "considerable discrepancies"; it was not read beyond the snippet. | 1 (analogue) | 0 | 0 | 0 |

Screened as context, overlap ≤ 1, not kept:
- **namboodri2026bayesian** (IJAMT 146, [10.1007/s00170-026-18920-x](https://doi.org/10.1007/s00170-026-18920-x); turning 1.4301; Abs). Bayesian credible intervals on wear and Taylor life with leave-one-insert-out R² 0.608–0.690. The uncertainty is model uncertainty, not label measurement.
- **nouioua2026energy** (IJAMT, [10.1007/s00170-026-19628-8](https://doi.org/10.1007/s00170-026-19628-8); Meta only, no abstract deposited). It belongs to the Saidi/Nouioua group to watch.
- Magalhães 2026 (Materials 19(6):1274; turning; FT). The 5 % repeatability concerns experiment repeats, not VB reading.

### 2b. Patents (all Pat-text unless stated)

| No. | Applicant | Pub. | Process | What it covers | Overlap |
|---|---|---|---|---|---|
| **CN121981975A** | Chengdu Tool Research Inst. | 2026-05-05 | cutting tools, generic | A reference mark is laser-etched or sprayed onto a non-cutting flank area, and images are registered at pixel level. It claims to remove error from installation posture, shooting angle, illumination and **tool-surface pollution**. It notes that **chip adhesion** corrupts edge-based references. No MSA or bias quantification (MT). | (i) 1, (ii) 1 |
| DE102012106139B4 | Hochschule Reutlingen | 2015-06-11 | in-machine; names turning inserts | A **cleaning step before optical wear determination** (solid, liquid or gaseous media), or software compensation of contamination. No measured effect of cleaning on VB. | (ii) 1 |
| US4845763A | General Motors | 1989-07-04 | single-point (turning) tools | States that VB width or length measurements are "only approximations and are not repeatable because of measurement error". Gives a two-measurement repeatability table for its vision method. | (i) 1 |
| EP3970113B1 | Siemens | 2023-05-03 | inserts (pixel classes) | Segmentation with a **BUE class** separate from flank wear, and VB from per-column counts. Does not quantify the BUE effect on VB. | (ii) 0–1 |
| WO2026168285A1 | Makino Milling Machine | 2026-08-13 | cutting edges | Generates training images to fill empty regions of feature space. It addresses label coverage, not label error. | 0 |
| EP2901221A1 | Blum-Novotest | 2015-08-05 | in-machine tool measurement | Snip only: a compressed-air and degreaser cleaning sequence before measuring. The DEPATISnet text was empty. | (ii) 0–1 |

**No patent located claims** any of the following: a reader × remount MSA of wear width, quantification of deposit-induced VB bias, or label-uncertainty-aware evaluation of wear models.

### 2c. Standards and round robins

- **ISO 3685:1993** (iTeh preview, FT-part to §8.2). The introduction treats "the specified accuracy" as a minimum requirement. **§8.3 "Tool wear measurements" lies outside the preview, so its content is UNKNOWN.** That includes any instruction to clean adherent material before measuring.
  - A WebSearch summary claimed ISO 3685 requires ×100–×500 magnification for wear measurement. It is **wrong**: the preview shows that range applies to *workpiece photomicrographs* (§4).
  - The preview also requires each edge to be examined at ×10 or more for defects before testing.
- **ISO 8688-1:1989** (preview to §7.3). §7.5 "Assessment of tool deterioration" and §9.5 "Measurements and recording of tool deterioration" are outside the preview, so their content is UNKNOWN.
- **No interlaboratory comparison or round robin of tool-wear (VB) measurement was located** in Crossref, WebSearch, German-language search or Europe PMC. Machining-metrology round robins exist for burrs (franke2009burr) and, secondhand, for edge radius.

### 2d. Records already screened, re-examined for S-A2

**Brili 2026 dataset** *(screened)*. The ReadMe and the 104-row CSV were re-read, and they **weaken (iii) as planned**:
- **The measurand is VBmax, not VB_B mean.** The nose radius (0.4 mm) is excluded. Insert: CNMG 120404 NGZ, AC4010K.
- **One person measured VB.** Ghavi's role is listed as "wear measurements". "Two independent experts" did only the four-class *usability* rating, and the CSV holds **one** "Expert opinion" column, so the individual ratings are not released. The research log's phrase "two-expert ratings" refers to the classes, not to VB.
- **Only 2 of 87 numeric VBmax values are ≤ 0.3 mm**, and 6 lie between 0.2 and 0.4 mm. The range is 0.20–2.44 mm. **A VB = 0.3 mm decision analysis is not possible on Brili.**
- **No cutting conditions are released**, so cross-speed transfer is impossible.
- Each sample comes as a raw image and as versions with VBmax marked and with area annotations (ReadMe). Readers must get only the raw images, or they will be anchored.
- No publication uses the dataset ("Links to publications: /"; DataCite citations 0).

**Nouioua dataset** *(screened)*:
- The annotator count is still UNKNOWN.
- The companion IEEE TIM article TIM-26-02081 was **not found** among the 2,917 TIM records since June 2025 (CR3), so **no published model comparison exists yet** to re-score.
- Its "repeated captures under varied illumination" offer a photometric repeat factor, but not a remount factor.

**Gültekin 2026** *(screened)*. Fresh snippets (Snip, unverified) say a single injected range error cut the feed–wear correlation from 0.97 to 0.03 and the clean-test R² from 0.996 to −0.87. The share of runs that rank feed first fell from 100 % to 20 % at five injected errors. This confirms it treats **gross corruption** of a public turning table (data integrity), not measurement-system structure.

---

## 3. Coverage of the five mandated search lines

1. **Before/after removal of adhesion or BUE (turning).** Pre-measurement etching is established practice, for example HF for Ti (Saketi 2019) and HCl for steels and Ni alloys (Seid Ahmed 2017; Hoier 2018/2019). Same-corner before/after comparisons exist for **3D wear and BUE volume** (Seid Ahmed 2017) and **topography** (Hoier 2018). A same-corner **VB** comparison is **proposed but not done** (Latifzada 2013). No record gives a paired VB difference in µm. Holst 2025 (milling) is still the only quantified cleaning effect *(screened)*.
2. **Re-annotation or inter-annotator agreement on public tool-wear image datasets.** None located. No work uses Brili or Nouioua. The nearest is a protocol and granularity audit of public **milling** corpora that re-scores published models (toolwearaudit2026).
3. **Patents.** None pre-empts any component (§2b). Cleaning before measurement (DE102012106139B4) and pollution-robust registration (CN121981975A) are patented as *device steps*, not as measured bias.
4. **ISO guidance and round robins.** The ISO 3685 §8.3 and ISO 8688-1 §7.5/§9.5 texts are **unread**. No tool-wear round robin was located.
5. **2025–2026 turning papers with reader × remount variance components.** None located. Pusma Jurado 2026 (turning) *estimates* about 10 µm without a design and simulates iid noise. Xiang 2026 *(screened)* has remount only.

---

## 4. Verdict (scientific-critical-thinking)

### 4.1 The question, restated

- **Population:** carbide turning-insert corners and public turning image sets.
- **Exposure:** the measurement-system structure, made up of reader, remount, repeat, instrument, wear stage and deposit, plus the deposit-induced shift on the cleaned edge.
- **Comparators:** iid label noise of equal variance (now used in Pusma Jurado 2026) and gross corruption (Gültekin 2026).
- **Outcomes:** variance components; the paired VB shift after cleaning; ranking reversal for published comparisons; JCGM 106 false-keep/false-replace risk at VB_B = 0.3 mm; and how much of a low-Vc transfer error the labels explain.

### 4.2 Verdict per component

| Component | Verdict | Nearest pre-emption | What remains open |
|---|---|---|---|
| **(i) Crossed MSA of mean VB, turning** | **Partly pre-empted** (method), **not located** (as specified) | loizou2015automated (broaching, wear area, operators × wear levels: Snip). Schmitt 2012 automated repeatability 7.5 µm, trade press *(screened)*. Daicu 2022, operators *(screened)*. Xiang 2026, remount *(screened)*. Uncertainty statements without a design: Ivester 2002, Latifzada 2013, Pusma Jurado 2026, US4845763A. | A crossed readers × remounts × repeats × instruments design on **turning VB_B**, with wear-stage and deposit strata and variance components with intervals. MSA of tool-wear measurement **as a method is not new** and must cite Loizou 2015. |
| **(ii) Cleaned-edge reference** | **Partly pre-empted** (procedure and qualitative paired comparison), **not located** (quantified VB bias) | Etching before measurement (Saketi 2019). Same-edge before/after volume (Seid Ahmed 2017) and topography (Hoier 2018). Proposed but undone (Latifzada 2013). Cleaning patented (DE102012106139B4). Holst 2025, milling *(screened)*. | The paired ΔVB_B (µm) on the same corner after removing deposits, with its dependence on Vc and wear stage. **Necessary added control:** etch-only or clean-only controls on unworn or already-cleaned corners, because the cleaning may change the measurand (Deng 2020, Snip; §4.3). |
| **(iii) Multi-reader re-measurement of public turning images** | **Not located** for reader re-measurement. **Partly** for "re-score a published comparison" (toolwearaudit2026, milling, label granularity). | toolwearaudit2026; Bilal 2024 (milling segmentation) *(screened)* | Reader re-measurement of public turning labels. **The plan's two named targets cannot carry it:** Brili has VBmax, a single measurer, almost no labels near 0.3 mm, no conditions and no published model. Nouioua has no published comparison yet. **ExtraDrey with Schibsdat 2026 (ZWF) is the viable target:** it is turning, has several Vc, a published sensor ranking with gaps of about 5 µm, and heightmaps. |
| **(iv) When structure changes rankings, decisions and transfer** | **Partly pre-empted** for rankings under *iid* noise in turning. **Not located** for measured structured error, for decisions with a measured u(VB) structure, and for cross-speed transfer. | pusmajurado2026physics (iid 5/10 µm Monte Carlo; turning). Gültekin 2026 (gross errors; turning) *(screened)*. Saidi 2026 (policy ranking) *(screened)*. General frame: Northcutt, Maier-Hein, Castro, JCGM 106 *(screened)*. | Using **measured** structured components (reader bias, stage-dependent variance, deposit shift), not iid noise, on **published turning comparisons** (Schibsdat 2026: about 5 µm gaps; Wan 2026: 0.2–1.7 µm gaps), with JCGM 106 risk at 0.3 mm, and a deposit-bias decomposition of a low-Vc transfer error. |

### 4.3 Critical issues the new evidence raises

1. **(Critical, novelty framing.)** "First to test whether VB label noise changes turning model rankings" is now **false** as worded. Pusma Jurado 2026 did it with iid noise. The claim must be "first with *measured, structured* error", and the iid arm must be framed as replicating their approach. S-A2's existing R1 rival (structured equals iid of equal energy) is the right falsifier. If the structured arm does not beat the iid arm on decision-relevant metrics, (iv) collapses into Pusma Jurado's result.
2. **(Critical, validity of (ii).)** The cleaned edge is **not ground truth. It is a different measurand.**
   - Etchants and ultrasonic or mechanical cleaning can remove loosened WC grains, coating fragments or binder. Saketi 2019 reports torn-out WC grains, attributed to the chip.
   - Deng 2020 (Snip) reports wear aggravated by repeated etching.
   - Two consequences:
     - (a) Cleaning must be **terminal**, done once per corner at the end of its life or stage. Otherwise later wear is contaminated.
     - (b) An **etch-only control** is needed: the same procedure on corners with no visible deposit, or a second cleaning of an already-cleaned corner. This bounds the artefact from cleaning itself.
   - Without these, ΔVB confounds deposit masking with etch damage.
3. **(Important, feasibility of (iii).)**
   - Brili cannot support decision (0.3 mm), mean-VB or transfer analyses.
   - The reader component estimated on *images* excludes the remount and focus components and, for pre-marked images, anchoring.
   - Re-measuring a dataset whose original label came from a *machine-vision program* (ExtraDrey) measures agreement of human readers with an algorithm, not reader variance around a human reference. That must be stated.
4. **(Important, standards gap.)** ISO 3685 §8.3 is unread. If it prescribes removing adherent material before measuring, (ii) becomes a measure of the bias from *not following* the standard. That is still useful, because the located practice is mixed: some labs etch before measuring (Saketi 2019), others report VB without stating, in the passages read, whether deposits were removed first (Seid Ahmed 2017; Hoier 2018). It must be worded that way. **A human should read §8.3 and Annex G of ISO 3685:1993 from the institute library before preregistration.**
5. **(Moderate, magnitude prior.)** Published turning gaps are small: about 5 µm (Schibsdat), 0.2–1.7 µm (Wan) and "comparable to about 10 µm" (Pusma Jurado). Even modest measured reader or remount components (Daicu's ≤ 8 µm between operator means) make reversals *likely* for these specific comparisons. Rival R2 (GRR too small to matter) is less credible for model rankings than for replacement decisions. This prior should be written into the preregistration so a "reversal found" result is not oversold. It would follow almost analytically.

### 4.4 Most defensible novelty claim, worded precisely

> "To our knowledge, no published study of **turning** has (a) estimated variance components of ISO 3685 mean flank-wear width VB_B in a crossed readers × remounts × repeats × instruments design stratified by wear stage and visible adhesion; (b) measured, on the same corners, the paired change in VB_B after terminal removal of adhered material, with an etch-only control for cleaning artefacts; or (c) used these *measured, structured* components to re-score a published turning model comparison on a public dataset and to compute JCGM 106 false-keep and false-replace risk at VB_B = 0.3 mm. Measurement-system analysis of tool-wear measurement is established in another process (Loizou et al. 2015, broaching). Etching before wear measurement is established practice (e.g., Saketi et al. 2019; Hoier et al. 2018). The sensitivity of turning wear-model comparisons to *independent* label noise has been examined (Pusma Jurado et al. 2026), and the general mechanisms are known (Northcutt et al. 2021; Maier-Hein et al. 2018; Castro et al. 2020; JCGM 106:2012). The contribution is the measured structure, the measured deposit bias, and their consequences for published turning results."

**Strength: moderate, domain-empirical, defensible**, provided:
- (1) the etch-only control and terminal cleaning are in the design;
- (2) (iii) targets ExtraDrey with the Schibsdat 2026 comparison, or another public turning set with a *published* comparison, instead of Brili or Nouioua;
- (3) the iid arm explicitly reproduces the Pusma Jurado approach as the comparator.

Component (ii) carries the clearest unoccupied ground. Component (iv)-transfer is the most original but the hardest to identify.

### 4.5 Coverage limits

- **Not read:**
  - Loizou 2015 full text (ScienceDirect 403; all its content is Snip). Its operator and replicate counts must be checked before it is cited.
  - Deng 2020 (Snip only).
  - Ivester 2002 full text (the ±3.5 µm figure is Snip).
  - Seid Ahmed 2017 Fig. 6 values.
  - Schibsdat 2026 ZWF full text, which would show whether it reports label uncertainty.
  - The ExtraDrey files and LabelDefinition.txt: the Adhesion class is Snip, and the annotator count is UNKNOWN.
  - The Wan 2026 full text (preprints.org blocked).
  - The remaining 48k characters of Pusma Jurado 2026, which hold its data-availability statement.
  - ISO 3685 §8.3 and ISO 8688-1 §§7.5 and 9.5.
- **Databases not searched:** OpenAlex and Semantic Scholar keyword search (budgets exhausted), Google Scholar, Scopus, Web of Science, IEEE Xplore, CNKI, J-PlatPat, CNIPA native search and Google Patents (bot-blocked; not circumvented).
- **Failed or degraded searches:**
  - CORE v3 Boolean search failed, so it is treated as not run.
  - DEPATISnet BI= queries hit the 1,000-record cap and include description text, so only the leading titles were screened.
  - Chinese and Japanese patent text was searched only through English abstracts and machine translation.
- **Absence statements** mean "not located in the sources and queries above". The Saidi/Nouioua group (TIM-26-02081 pending) and the Rudolfovo group (Brili) could publish a reader or annotator analysis of their own datasets at any time. **Re-run CR2, CR3, D1 and D2 before submission.**

---

## Provenance

- **DOI verification:** all 14 new DOIs resolved on Crossref (13) or DataCite (ExtraDrey). Title, first author and year were checked. All 14 were converted with `citation-management/scripts/doi_to_bibtex.py` (14/14).
  - The Ivester 2002 Crossref title carries a stray `<sup>*</sup>`.
  - The ZWF Crossref title includes a German subtitle not shown above.
  - Scratch BibTeX: `C:\Users\HP\AppData\Local\Temp\claude\s\602293843539\scratchpad\attackSA2\attackSA2.bib`. It was not added to `refs/library.bib`.
- **Records without a DOI:**
  - latifzada2013estimation (DiVA diva2:665068);
  - hoier2019effect (ISBN 978-91-7905-141-9);
  - toolwearaudit2026 (GitHub repository);
  - the patents, by publication number from DEPATISnet.
- **Not used as evidence (Snip only):**
  - Loizou 2015 MSA details;
  - Ivester's ±3.5 µm;
  - Deng's etching-cycle effect and "57 % adhesive wear";
  - the ExtraDrey Adhesion class;
  - EP2901221A1's cleaning sequence;
  - the new Gültekin numbers;
  - the IFW 2008 edge-radius round robin;
  - the CIRP burr working-group attribution of Franke 2009.
- **Process tags:**
  - **turning:** pusmajurado2026physics, latifzada2013estimation, seidahmed2017investigation, hoier2018study, hoier2019effect, saketi2019experimental, fernandes2026tool, schibsdat2026sensorvergleich, schibsdat2026extradrey, wan2026cutter, namboodri2026bayesian, US4845763A;
  - **broaching:** loizou2015automated;
  - **milling:** deng2020comprehensive, toolwearaudit2026 (with bearings);
  - **turning, process detail UNKNOWN:** ivester2002accelerated (NIST AMM);
  - **generic or unspecified:** CN121981975A, DE102012106139B4, EP3970113B1, WO2026168285A1;
  - **burr metrology:** franke2009burr.

  No milling, broaching or other-process evidence is presented as turning evidence.
