# Synthesis report: novelty campaign 2026-12-25 (Phase 3, analysis)

> **Location note.** This file was meant for `btp-auto-research/knowledge/reviews/campaign-2026-12-25/synthesis.md`. The ARS write-scope guard on the synthesis agent allows writes only under `phase3_*/**` at the workspace root, so it was written to `phase3_synthesis/synthesis.md`. The caller should move it to the campaign folder. In-text references to "this folder" mean the campaign folder.

> Status: an analysis artefact for team review. It is not a manuscript section and not a `knowledge/CLAIMS.md` entry. No finding here is VERIFIED-FULLTEXT or VERIFIED-ABSTRACT on my authority. Every finding keeps the access level recorded by the lit agent who read it.

## 0. Scope, inputs and rules

- **Role.** ARS synthesis agent, Phase 3 (analysis) only. I wrote no draft, review or revision, and I edited no other file. Nothing is committed.
- **Inputs read in full** (all in `knowledge/reviews/campaign-2026-12-25/`):
  - `lit-A-evaluation-labels.md`, `lit-B-active-sensing.md`, `lit-C-physics-models.md`, `lit-D-datasets-sensing.md`, `lit-E-metrology.md`;
  - `threats-current-premise.md`, `candidates-v1.md`, `RESEARCH-LOG.md`;
  - the repo's `AGENTS.md`.

  I also read `prediction-matrix-v1.csv` and `experiments/label-thinning-gain/` (`hypothesis.json`, run `2026-12-19-01-label-mask/REPORT.md`), but only to check overlap.
- **Methods (ARS synthesis protocol).**
  - Thematic, framework and critical-interpretive synthesis.
  - Contradiction resolution (Step 3) and a cross-paper tension inventory (Step 3b).
  - Gap analysis.
  - Appraisal used the scientific-critical-thinking discipline. I kept lit-E's uncertainty-and-units rule: ± quantities of different kinds are never pooled.
- **Rules applied.**
  1. **No new reference.** Records are cited only by the citekeys, DOIs, patent numbers or dataset IDs that appear in the campaign files. I did no searching and read no primary source in this step.
  2. **Turning and milling stay separate.** Every theme has a turning block and a separate "milling and other" block (AGENTS.md rule 6).
  3. **Numbers** come only from the campaign files. Lit-agent inferences are labelled INFERENCE (lit-X). My own arithmetic is labelled SYNTHESIS ARITHMETIC. My judgements are labelled INDEPENDENT JUDGEMENT.
  4. **Access levels** are inherited:

     | Code | Meaning |
     |---|---|
     | FT | full text |
     | Abs | abstract |
     | Desc | repository description or README |
     | Snip | search-snippet text |
     | Meta | metadata only |
     | repo card | a finding carried from an existing `knowledge/cards/` file, as quoted in a campaign file |
- **Citation markers (ARS two- and three-layer form).** Each visible citekey is followed by a hidden `ref` marker and an `anchor` marker. Anchor kinds:
  - `section:abstract` for findings read at abstract level.
  - `section:record-description` for repository text.
  - `section:<locator>` where the lit file records a table or section.
  - `quote:` for short phrases the lit files quote verbatim.
  - `none` where the campaign context holds no locator. This deliberately sends the record to the provenance gate. It is expected for Snip and Meta records, and for FT reads whose lit file gives no locator.
- **Deliberate departure from the marker rule.** Some records have no citekey anywhere in the campaign files: repo-screened items named only by author and year (Abeni, Jemielniak, Pálmai, Albertelli, Moriwaki, Kisel, Koren, Kaye, Lim, Stemmer), patents named only by number (Werthwein WO2023036828A1), and datasets named by lit-D ID. These carry **no** `ref` marker, because inventing a slug would breach AGENTS.md rule 3. They are listed in Appendix A.

## 0.1 Claim intent manifest (pre-commitment)

This repo has no Material Passport file, and this task allows only `synthesis.md`. The one manifest for this invocation is therefore embedded here, for the integrator to transfer. No orchestrator allocated a `manifest_id`, so this agent generated one. `emitted_at` is approximate.

```json
{
  "manifest_version": "1.0",
  "manifest_id": "M-2026-12-25T12:00:00Z-5c3a",
  "emitted_by": "synthesis_agent",
  "emitted_at": "2026-12-25T12:00:00Z",
  "session_id": "campaign-2026-12-25-phase3-synthesis",
  "claims": [
    {"claim_id": "C-001", "claim_text": "In milling, the split design and calibration unit change reported VB error, model ranking and interval coverage; turning wear evidence is limited to edge- or tool-wise holdouts and no screened turning record holds out a whole cutting-speed level with coverage.", "intended_evidence_kind": "empirical", "planned_refs": ["smakova2026protocol", "zhang2026randomsplit", "ting2026crosstool", "huynh2026conformal", "schwarz2026wavelet", "pusmajurado2026fewshot", "tavares2026integration"], "negative_constraints": [{"constraint_id": "NC-C001-1", "rule": "Do not present milling magnitudes as turning magnitudes."}]},
    {"claim_id": "C-002", "claim_text": "Reported turning VB label spread is component-specific (about 2-12 um remount SD, about 8 um between reader means, up to 68 um locally) and no turning source gives a combined budget.", "intended_evidence_kind": "empirical", "planned_refs": ["daicu2022methodology", "xiang2026optical", "sassi2022invision", "sun2018onmachine", "saidi2025stellite"], "negative_constraints": [{"constraint_id": "NC-C002-1", "rule": "Do not pool different kinds of +/- quantity into one uncertainty."}]},
    {"claim_id": "C-003", "claim_text": "Released benchmark wear labels are often smoothed or interpolated, including the Vicomtech turning set used by the repo's public benchmark.", "intended_evidence_kind": "empirical", "planned_refs": ["ting2026crosstool", "vonhahn2022bestpractices", "debarrena2023brnn"]},
    {"claim_id": "C-004", "claim_text": "Each element of the paired reference-speed cut is anticipated in patents or turning literature; its measured value and cost at held-out speeds was not found.", "intended_evidence_kind": "empirical", "planned_refs": ["yoshino2010twospeed", "nagasue2019testworkpiece", "avantec2020testmachining", "fili2009pruefschnitt"], "negative_constraints": [{"constraint_id": "NC-C004-1", "rule": "Do not describe snippet-level patents beyond their snippet text."}]},
    {"claim_id": "C-005", "claim_text": "Inspection stops and short speed excursions can change later wear in turning, which threatens any added-cut design.", "intended_evidence_kind": "empirical", "planned_refs": ["pereira2009interruptions", "memarianpour2021initial"]},
    {"claim_id": "C-006", "claim_text": "Sparse optical inspections fused with a sensor state-space model exist in turning since 1993; calibrated between-inspection intervals are not shown in any record read.", "intended_evidence_kind": "empirical", "planned_refs": ["parkulsoy1993theory", "parkulsoy1993experiment", "niaki2016ekf", "nouioua2026observer"]},
    {"claim_id": "C-007", "claim_text": "Bayesian Taylor updating in turning exists for held-out speed-feed combinations, with lit-C inferences of under-coverage.", "intended_evidence_kind": "empirical", "planned_refs": ["karandikar2014bayes", "karandikar2013rul"]},
    {"claim_id": "C-008", "claim_text": "Evidence on additivity of wear under speed change in turning is mixed and confounded by design differences.", "intended_evidence_kind": "empirical", "planned_refs": ["memarianpour2021initial", "chen1988rapid"]},
    {"claim_id": "C-009", "claim_text": "No open turning dataset in the searched repositories combines replicated inserts at several speeds, measured VB, and paired reference and low-cost sensors.", "intended_evidence_kind": "empirical", "planned_refs": ["mitrovic2025sound", "denkena2026timeseries", "nouioua2026telecentric"]},
    {"claim_id": "C-010", "claim_text": "By the stated grading rule, every candidate-supporting gap is weak except the dataset gap (moderate), and no candidate yet meets stop criterion Q1.", "intended_evidence_kind": "normative", "planned_refs": []},
    {"claim_id": "C-011", "claim_text": "K2 with K8 folded in is the best-supported candidate, K1 a conditional companion and K4 a conditional desk alternative; K3 is rejected, K5 rejected on public data, K6 and K9 blocked, K7 and K10 weakened.", "intended_evidence_kind": "normative", "planned_refs": []},
    {"claim_id": "C-012", "claim_text": "The research log misstates the direction of the Pereira 2009 inspection-stop effect.", "intended_evidence_kind": "empirical", "planned_refs": ["pereira2009interruptions"]}
  ],
  "manifest_negative_constraints": [
    {"constraint_id": "MNC-1", "rule": "No milling, drilling or gear-cutting evidence is presented as turning evidence."},
    {"constraint_id": "MNC-2", "rule": "No novelty or priority is asserted as established; every gap is a search-coverage statement with a graded evidence strength."},
    {"constraint_id": "MNC-3", "rule": "No reference beyond those in the campaign files; no number not in those files unless labelled as synthesis arithmetic."},
    {"constraint_id": "MNC-4", "rule": "No description of the method or results of metadata-only or snippet-only records beyond what the lit file records."}
  ]
}
```

---

## 1. Literature matrix

The matrix covers every record cited in §2–§7, except unread metadata-only records, which are listed in §5 instead.

**Theme columns.**

| Column | Theme |
|---|---|
| E | evaluation, splits and UQ coverage |
| L | label metrology and label processing |
| A | active or diagnostic sensing |
| P | physics, state-space and additivity |
| D | datasets |
| S | low-cost versus reference sensing |

**Cell codes.**

| Code | Meaning |
|---|---|
| N | narrows or pre-empts a candidate claim |
| G | gap evidence: a limit the authors state, or an absence tested in that record |
| M | magnitude or method input |
| C | context |

### 1a. Turning

| Record | Access | E | L | A | P | D | S | Bears on |
|---|---|---|---|---|---|---|---|---|
| [smakova2026protocol]<!--ref:smakova2026protocol--><!--anchor:none:--> (turning arm: Ra and HV30, not wear) | FT | N | | | | | | K3, K5 |
| [smakova2026faatf]<!--ref:smakova2026faatf--><!--anchor:section:abstract--> (Ra and HV30) | Abs | C | | | | | | K3 |
| [schwarz2026wavelet]<!--ref:schwarz2026wavelet--><!--anchor:quote:concern%20generalization%20to%20unseen%20cutting%20edges%2C%20not%20to%20unseen%20cutting%20conditions--> | Abs | G | C | | | | G | K5, K7 |
| [pusmajurado2026fewshot]<!--ref:pusmajurado2026fewshot--><!--anchor:none:--> | repo card | N | | | | | | K4, K5 |
| [colantonio2024bootstrap]<!--ref:colantonio2024bootstrap--><!--anchor:none:--> | repo card | C | | | | | | K5 |
| [namboodri2026processaware]<!--ref:namboodri2026processaware--><!--anchor:none:--> | repo card | C | | | | | | K5 |
| [zhang2018robust]<!--ref:zhang2018robust--><!--anchor:section:abstract--> | Abs | C | M | | | | | K1, K5 |
| [tavares2026integration]<!--ref:tavares2026integration--><!--anchor:section:abstract--> (review, turning and milling) | Abs | N, G | | | C | | | K1, K4, K5 |
| [bull2019active]<!--ref:bull2019active--><!--anchor:section:4.1--> | FT | M | | C | | | | K6, K10 |
| [pereira2009interruptions]<!--ref:pereira2009interruptions--><!--anchor:section:Table-4.15--> | FT (MSc thesis) | | M | M | | | | K10, K6, K2 |
| [fili2009pruefschnitt]<!--ref:fili2009pruefschnitt--><!--anchor:quote:almost%20cycle-time%20neutral--> | FT (trade article) | | | N | | | | K10 |
| [park1993observer]<!--ref:park1993observer--><!--anchor:section:abstract--> = [parkulsoy1993theory]<!--ref:parkulsoy1993theory--><!--anchor:section:abstract--> + [parkulsoy1993experiment]<!--ref:parkulsoy1993experiment--><!--anchor:section:abstract--> | Abs | | | C | N | | | K6 |
| [niaki2016ekf]<!--ref:niaki2016ekf--><!--anchor:section:abstract--> | Abs | | | | C | | | K6 |
| [sadhukhan2021ukf]<!--ref:sadhukhan2021ukf--><!--anchor:section:abstract--> | Abs | | | | C | | | K6 |
| [wang2021pf]<!--ref:wang2021pf--><!--anchor:section:abstract--> | Abs | | | | C | | | K6 |
| [leonardi2026kalman]<!--ref:leonardi2026kalman--><!--anchor:section:record-description--> | Desc | | | | C | C | | K6 |
| [nouioua2026observer]<!--ref:nouioua2026observer--><!--anchor:section:record-description--> | Desc | | | | N | C | | K6 |
| [nouioua2026telecentric]<!--ref:nouioua2026telecentric--><!--anchor:section:record-description--> | Desc | | M | | | M | | K2 |
| [karandikar2014bayes]<!--ref:karandikar2014bayes--><!--anchor:section:Table-2--> | FT | N | | | N | | | K4, K5 |
| [karandikar2013rul]<!--ref:karandikar2013rul--><!--anchor:section:4--> | FT | | | | N | | | K4 |
| [wang2023cognitive]<!--ref:wang2023cognitive--><!--anchor:section:abstract--> | Abs | | | | C | | | K4 |
| [gao2021approximate]<!--ref:gao2021approximate--><!--anchor:section:abstract--> | Abs | | | | C | | | K4 |
| [memarianpour2021initial]<!--ref:memarianpour2021initial--><!--anchor:section:Table-3--> | FT | | | M | M | | | K10, K4, K9 |
| [memarianpour2020initial]<!--ref:memarianpour2020initial--><!--anchor:section:abstract--> | Abs | | | | M | | | K9 |
| [zhuang2021digital]<!--ref:zhuang2021digital--><!--anchor:section:4.1--> | FT | | | | C | | | – |
| [youn2000static]<!--ref:youn2000static--><!--anchor:section:abstract--> | Abs | | | C | | | | K10 |
| [lutz2021batch]<!--ref:lutz2021batch--><!--anchor:section:4--> | FT | | | C | | | | K10 |
| [sukvittayawong1991force]<!--ref:sukvittayawong1991force--><!--anchor:section:abstract--> | Abs | | | C | | | | K10 |
| [giraudeau2007frequency]<!--ref:giraudeau2007frequency--><!--anchor:section:abstract--> | Abs | | | C | | | | – |
| [sahu2026taptest]<!--ref:sahu2026taptest--><!--anchor:section:record-description--> (provenance caution) | Desc | | | C | | C | | K10 |
| [daicu2022methodology]<!--ref:daicu2022methodology--><!--anchor:none:--> | repo card | | M | | | | | K2, K1 |
| [xiang2026optical]<!--ref:xiang2026optical--><!--anchor:none:--> | repo card | | M | | | | | K2 |
| [xiang2025optomechatronic]<!--ref:xiang2025optomechatronic--><!--anchor:section:abstract--> (sphere artefact) | Abs | | M | | | | | K2 |
| [sun2018onmachine]<!--ref:sun2018onmachine--><!--anchor:section:Table-2--> | FT | | M | | | | | K2 |
| [sassi2022invision]<!--ref:sassi2022invision--><!--anchor:section:4--> | FT (MASc thesis) | | M | | | | | K2 |
| [saidi2025stellite]<!--ref:saidi2025stellite--><!--anchor:section:2.3--> | FT | | M | | | | | K1, K2 |
| [seemann2026challenges]<!--ref:seemann2026challenges--><!--anchor:quote:no%20calibrated%20flank%20wear%20width%20values%20were%20available--> | FT | C | G | | | | | K1, K2 |
| [schibsdat2026heightmaps]<!--ref:schibsdat2026heightmaps--><!--anchor:section:abstract--> | Abs | | C | | | | | K2 |
| [petrovicsavic2025morphological]<!--ref:petrovicsavic2025morphological--><!--anchor:section:abstract--> | Abs | | C | | | | | K2 |
| [elbah2025deeptransfer]<!--ref:elbah2025deeptransfer--><!--anchor:section:abstract--> (preprint) | Abs | | C | | | | | K1 |
| [debarrena2023brnn]<!--ref:debarrena2023brnn--><!--anchor:none:--> (Vicomtech set, lit-D T2) | repo card + README | C | M | | | M | | K1, K5 |
| [mitrovic2025sound]<!--ref:mitrovic2025sound--><!--anchor:none:--> | FT | | | | | C | N | K7 |
| [denkena2026timeseries]<!--ref:denkena2026timeseries--><!--anchor:none:--> | FT (partial) | | | | | C | N | K7 |
| [diazsalamanca2024turning]<!--ref:diazsalamanca2024turning--><!--anchor:section:abstract--> | Abs | | | | | C | N | K7 |
| [denkena2020feeling]<!--ref:denkena2020feeling--><!--anchor:quote:can%20compete%20with%20a%20force%20dynamometer%2C%20especially%20for%20roughing%20operations--> | Abs | | | | | | N | K7 |
| [denkena2021stock]<!--ref:denkena2021stock--><!--anchor:section:abstract--> | Abs | | | | | | C | K7 |
| [kuntoglu2020sensorial]<!--ref:kuntoglu2020sensorial--><!--anchor:section:abstract--> | Abs | | | | | | N | K7 |
| [kossakowska2021suitability]<!--ref:kossakowska2021suitability--><!--anchor:quote:no%20SF%20is%20always%20related%20to%20the%20tool%20wear--> | Abs | | | | | | M | K7 |
| [panesso2025printed]<!--ref:panesso2025printed--><!--anchor:section:abstract--> | Abs | | | | | | C | K7 |
| [bergs2021internal]<!--ref:bergs2021internal--><!--anchor:section:abstract--> | Abs | | | | | | C | K7 |
| [failing2023lowcost]<!--ref:failing2023lowcost--><!--anchor:section:abstract--> | Abs | | | | | | C | K7 |
| [steckel2024ultrasonic]<!--ref:steckel2024ultrasonic--><!--anchor:section:abstract--> | Abs | | | | | | C | K7 |
| [kim2024smartphone]<!--ref:kim2024smartphone--><!--anchor:none:--> | repo card | C | | | | | N | K7 |
| [schibsdat2026sensorvergleich]<!--ref:schibsdat2026sensorvergleich--><!--anchor:none:--> | repo card | | | | | | N | K7 |

### 1b. Patents (process as stated per record)

| Record | Process | Access | A | Bears on |
|---|---|---|---|---|
| [yoshino2010twospeed]<!--ref:yoshino2010twospeed--><!--anchor:section:claim-1--> (Okuma JP5543890B2) | Main embodiment is a machining centre. An NC lathe is named as applicable. | FT via machine translation and a summarising fetch. Claim text not verified verbatim. | N | K10 |
| [nagasue2019testworkpiece]<!--ref:nagasue2019testworkpiece--><!--anchor:none:--> (Fanuc US10705000B2) | UNKNOWN | Snip | N | K10 |
| [avantec2020testmachining]<!--ref:avantec2020testmachining--><!--anchor:none:--> (Avantec DE102020203375A1) | General cutting | Snip | N | K10 |
| [ishida2020testmachining]<!--ref:ishida2020testmachining--><!--anchor:none:--> (Mitsubishi US20230120046A1) | Milling machine, lathe or drill | FT, partial | C | K10 |
| [fanuc_us5568028]<!--ref:fanuc_us5568028--><!--anchor:none:--> | UNKNOWN | Snip | C | K10 |
| [nakamuratome1994testload]<!--ref:nakamuratome1994testload--><!--anchor:none:--> | Lathe maker; process UNKNOWN | Snip | C | K10 |

### 1c. Milling, drilling and gear cutting (method evidence only, never turning evidence)

| Record | Process | Access | E | L | A | P | S | Bears on |
|---|---|---|---|---|---|---|---|---|
| [smakova2026protocol]<!--ref:smakova2026protocol--><!--anchor:none:--> (NASA milling VB arm) | milling | FT | N | | | | | K3, K5 |
| [ting2026crosstool]<!--ref:ting2026crosstool--><!--anchor:quote:would%20likely%20be%20larger%20against%20raw%20per-pass%20readings--> | milling | FT of preprint v2 | N | N | | | | K1, K3 |
| [zhang2026randomsplit]<!--ref:zhang2026randomsplit--><!--anchor:section:record-description--> | milling | Desc | N | C | | | | K3 |
| [ozdamarosman2026protocol]<!--ref:ozdamarosman2026protocol--><!--anchor:section:record-description--> | milling | Desc | N | | | | | K3 |
| [balla2026leakagefree]<!--ref:balla2026leakagefree--><!--anchor:section:record-description--> | milling | Desc | N | | | | | K3 |
| [turin2026leakagesafe]<!--ref:turin2026leakagesafe--><!--anchor:none:--> | milling | FT (preprint) | C | M | | | | K1 |
| [huynh2026conformal]<!--ref:huynh2026conformal--><!--anchor:none:--> | milling | FT | N | | | | | K5, K8 |
| [raszka2026conformal]<!--ref:raszka2026conformal--><!--anchor:section:record-description--> | milling | Desc | N | | | | | K8 |
| [vonhahn2022bestpractices]<!--ref:vonhahn2022bestpractices--><!--anchor:none:--> | milling, plus industrial data (process not stated) | FT | C | M | | | | K1 |
| [schueller2022generalizability]<!--ref:schueller2022generalizability--><!--anchor:quote:Changes%20in%20cutting%20speed%20were%20found%20to%20display%20a%20large%20effect%20on%20model%20performance--> | milling | Abs | M | | | | M | K5, K7 |
| [li2024cuttingconditions]<!--ref:li2024cuttingconditions--><!--anchor:section:abstract--> | milling | Abs | C | | | | | K5 |
| [kim2023mdn]<!--ref:kim2023mdn--><!--anchor:section:abstract--> | milling | Abs | C | | | | | K5 |
| [kim2023bayesian]<!--ref:kim2023bayesian--><!--anchor:section:abstract--> | milling | Abs | C | | | | | K5 |
| [park2026expertlabels]<!--ref:park2026expertlabels--><!--anchor:section:abstract--> (anomaly labels) | milling | Abs | M | M | | | | K1 |
| [bilal2024annotation]<!--ref:bilal2024annotation--><!--anchor:section:Tables-A1-A2--> | milling | FT | | N | | | | K2 |
| [yoshida2026mcol]<!--ref:yoshida2026mcol--><!--anchor:section:Table-4--> | milling | FT | | M | | | | K2 |
| [holst2025segmentation]<!--ref:holst2025segmentation--><!--anchor:none:--> | milling | repo card | | M | | | | K2 |
| [pan2026masklennet]<!--ref:pan2026masklennet--><!--anchor:section:2.1.3--> | milling | FT | | G | | | | K1, K2 |
| [ahangar2026trustworthy]<!--ref:ahangar2026trustworthy--><!--anchor:section:6.21--> and its preprint [ahangar2026bias]<!--ref:ahangar2026bias--><!--anchor:section:abstract--> | milling (MATWI) | FT / Abs | | G | | | | K1, K2 |
| [papenberg2024illumination]<!--ref:papenberg2024illumination--><!--anchor:section:abstract--> | milling | Abs | | C | | | | K2 |
| [huang2026crosscondition]<!--ref:huang2026crosscondition--><!--anchor:section:abstract--> | milling | Abs | | | | | C | K7 |
| [sun2022transducer]<!--ref:sun2022transducer--><!--anchor:section:abstract--> | milling | Abs | | | | | C | K7 |
| [liu2020calibration]<!--ref:liu2020calibration--><!--anchor:section:abstract--> | milling | Abs | | | C | | | K10 |
| [ritou2006versatile]<!--ref:ritou2006versatile--><!--anchor:section:abstract--> | milling | Abs | | | C | | | K10 |
| [chen2026pinn]<!--ref:chen2026pinn--><!--anchor:section:abstract--> | milling | Abs | | | | C | | – |
| [pashmforoush2025milling]<!--ref:pashmforoush2025milling--><!--anchor:section:abstract--> | milling | Abs | | | | C | | – |
| [ponce2026drilling]<!--ref:ponce2026drilling--><!--anchor:section:abstract--> | drilling | Abs | | | | N | | K4, K6 |
| [marciniak2026hobbing]<!--ref:marciniak2026hobbing--><!--anchor:section:abstract--> | gear hobbing | Abs | | C | | | | K2 |
| [kamratowski2025gear]<!--ref:kamratowski2025gear--><!--anchor:section:abstract--> | gear cutting | Abs | | M | | | | K2 |

### 1d. Process unknown, computational, method and reviews

| Record | Process | Access | E | L | A | P | Bears on |
|---|---|---|---|---|---|---|---|
| [bernini2024hybrid]<!--ref:bernini2024hybrid--><!--anchor:section:abstract--> | UNKNOWN (likely turning, unverified) | Abs | N? | | | N? | K4, K5, K6 |
| [cheng2026domaingen]<!--ref:cheng2026domaingen--><!--anchor:section:abstract--> | UNKNOWN | Abs | C | | | | K5 |
| [laakso2019logit]<!--ref:laakso2019logit--><!--anchor:section:abstract--> | UNKNOWN | Abs | | | | C | K4 |
| [zawada2026stochastic]<!--ref:zawada2026stochastic--><!--anchor:section:abstract--> | UNKNOWN | Abs | | | | C | – |
| [moliner2021scarce]<!--ref:moliner2021scarce--><!--anchor:section:abstract--> (roughness target) | UNKNOWN | Abs | | | | C | K6 |
| [chen1988rapid]<!--ref:chen1988rapid--><!--anchor:section:abstract--> | UNKNOWN (tool-life testing) | Abs | | | M | M | K10 |
| [treiss2021uncertainty]<!--ref:treiss2021uncertainty--><!--anchor:quote:a%20perfect%20human%20segmentation--> | UNKNOWN | FT (arXiv) | | C | | | K2 |
| [ravshanov2026propagation]<!--ref:ravshanov2026propagation--><!--anchor:quote:computational%20and%20synthetic%20experiments%20rather%20than--> | computational | FT | | C | | | K2 |
| [makhesana2025comparative]<!--ref:makhesana2025comparative--><!--anchor:section:abstract--> | inserts; process not stated | Abs | | C | | | K2 |
| [westphal2022automation]<!--ref:westphal2022automation--><!--anchor:section:abstract--> | UNKNOWN | Abs | | C | | | K2 |
| [karandikar2019shopfloor]<!--ref:karandikar2019shopfloor--><!--anchor:section:abstract--> (simulated data) | generic | Abs | C | | | | K8 |
| [smakova2026review]<!--ref:smakova2026review--><!--anchor:section:abstract--> | general manufacturing | Abs | M | | | | K3 |
| [roberts2017crossvalidation]<!--ref:roberts2017crossvalidation--><!--anchor:section:abstract--> | method | Abs | M | | | | K5 |
| [tibshirani2019covariate]<!--ref:tibshirani2019covariate--><!--anchor:section:abstract--> | method | Abs | M | | | | K5 |
| [kapoor2023leakage]<!--ref:kapoor2023leakage--><!--anchor:section:abstract--> | method | Abs | C | | | | – |

---

## 2. Thematic synthesis

### Theme 1. The evaluation design decides the answer, and the decisive evidence is milling

**Evidence strength.** Strong for the general mechanism in milling (several FT reads plus method literature). Emerging for turning VB.

**Sources.** 24 in total: 9 turning, 11 milling, 4 method.

**Turning evidence.**
- **Split comparison exists in turning, but not for wear.**
  - [smakova2026protocol]<!--ref:smakova2026protocol--><!--anchor:none:--> compared row-wise, grouped, LOCO and nested validation on hard-turned 51CrV4, with Ra and HV30 as targets. Row-wise conformal intervals covered 73% against a 90% target. Because the factors were fully crossed without replication, grouped CV necessarily predicted unseen combinations.
  - [smakova2026faatf]<!--ref:smakova2026faatf--><!--anchor:section:abstract--> used specimen-grouped nested CV on the same material. Multiplicity-corrected tests did not establish that any model was superior.
- **Turning wear studies hold out edges or tools, not speed levels.**
  - [schwarz2026wavelet]<!--ref:schwarz2026wavelet--><!--anchor:quote:concern%20generalization%20to%20unseen%20cutting%20edges%2C%20not%20to%20unseen%20cutting%20conditions--> says its results concern unseen edges, not unseen conditions. Its target is projected wear area in pixels.
  - [pusmajurado2026fewshot]<!--ref:pusmajurado2026fewshot--><!--anchor:none:--> (repo card) reports 90–95% coverage with tool-grouped cross-conformal bands. Its design is a 3 × 3 × 2 factorial with one test per condition, so every speed level stays in training.
  - [karandikar2014bayes]<!--ref:karandikar2014bayes--><!--anchor:section:Table-2--> predicted two held-out (V, f) combinations, but both speeds also appear in the update set.
- **Cross-material transfer with uncertainty bounds exists.** [zhang2018robust]<!--ref:zhang2018robust--><!--anchor:section:abstract--> trained on 4140 and predicted Inconel 718 turning with RMSE 7.80 µm. Its abstract does not report coverage.
- **Leakage occurs in turning work too.** [bull2019active]<!--ref:bull2019active--><!--anchor:section:4.1--> tested on every other sample from the same run.
- **At review level**, [tavares2026integration]<!--ref:tavares2026integration--><!--anchor:section:abstract--> pooled turning and milling across 122 studies. It found within-dataset partitioning in 59.0%, explicit out-of-distribution (OOD) testing in 31.1%, and no cross-machine validation.

**Milling and method evidence (method only).**
- **The split changes error and ranking.**
  - On NASA milling VB, row-wise CV in [smakova2026protocol]<!--ref:smakova2026protocol--><!--anchor:none:--> underestimated new-tool error by 25–30%. LOCO raised error by 4–11% relative to grouped CV for four of five models.
  - In [zhang2026randomsplit]<!--ref:zhang2026randomsplit--><!--anchor:section:record-description-->, ExtraTrees had late-stage RMSE 0.78 under the leaky split but ranked sixth (33.25) under LOTO.
  - In [ting2026crosstool]<!--ref:ting2026crosstool--><!--anchor:none:-->, LOTO folds gave R² of 0.8935, 0.8743 and −0.607. A no-signal mean-curve baseline reached 38–41 µm, against 9–10 µm for the sensor model, in accelerated wear.
  - Three further deposits compare splits in milling: [ozdamarosman2026protocol]<!--ref:ozdamarosman2026protocol--><!--anchor:section:record-description-->, [balla2026leakagefree]<!--ref:balla2026leakagefree--><!--anchor:section:record-description--> and [turin2026leakagesafe]<!--ref:turin2026leakagesafe--><!--anchor:none:-->.
- **The calibration unit decides coverage.**
  - In [smakova2026protocol]<!--ref:smakova2026protocol--><!--anchor:none:-->, row-wise conformal intervals covered 81% of runs but only 44% of whole lives. Grouped row-level calibration gave 92% marginal and 75% whole-life coverage. Cluster-level calibration gave 94% simultaneous coverage, with intervals 2.1 mm wide on average. Conformal intervals were **not** evaluated under LOCO.
  - [huynh2026conformal]<!--ref:huynh2026conformal--><!--anchor:none:--> reached 0.880 at the 90% level under LOTO, and declined to assert a finite-sample guarantee.
- **Which factor shifts matters.** [schueller2022generalizability]<!--ref:schueller2022generalizability--><!--anchor:quote:Changes%20in%20cutting%20speed%20were%20found%20to%20display%20a%20large%20effect%20on%20model%20performance--> found speed shifts the most damaging (leave-one-group-out 92.4% against 10-fold 98.9%). [li2024cuttingconditions]<!--ref:li2024cuttingconditions--><!--anchor:section:abstract-->, [kim2023mdn]<!--ref:kim2023mdn--><!--anchor:section:abstract--> and [kim2023bayesian]<!--ref:kim2023bayesian--><!--anchor:section:abstract--> transfer across conditions but report no coverage in their abstracts.
- **Method sources.**
  - [roberts2017crossvalidation]<!--ref:roberts2017crossvalidation--><!--anchor:section:abstract-->: blocking in predictor space suits extrapolation goals.
  - [smakova2026review]<!--ref:smakova2026review--><!--anchor:section:abstract-->: in simulation, row-wise optimism grows with within-specimen correlation.
  - [tibshirani2019covariate]<!--ref:tibshirani2019covariate--><!--anchor:section:abstract-->: weighted conformal prediction needs a known or well-estimated likelihood ratio, and assumes P(Y|X) is unchanged.

**Synthesis.**
- **One design error, two symptoms.** The milling sources converge on a single explanation. Reported accuracy and reported coverage are both statements about exchangeability between calibration and test units. Both fail when the test unit is coarser than the calibration unit: window, then tool, then whole tool life, then condition. Ranking reversals ([zhang2026randomsplit]<!--ref:zhang2026randomsplit--><!--anchor:section:record-description-->, [ting2026crosstool]<!--ref:ting2026crosstool--><!--anchor:none:-->) and under-coverage ([smakova2026protocol]<!--ref:smakova2026protocol--><!--anchor:none:-->, [huynh2026conformal]<!--ref:huynh2026conformal--><!--anchor:none:-->) are two symptoms of that one error, not two separate findings.
- **The size of the penalty depends on which factor shifts.** Smakova's LOCO on NASA cost only 4–11%, but lit-D M2 says the NASA cases vary depth of cut, feed and material, not speed. Schueller found speed shifts the most damaging. A whole-speed holdout is therefore plausibly the hardest test. That is milling evidence.
- **A non-obvious, testable prediction for K5 (INDEPENDENT JUDGEMENT).** The standard repair for shifted covariates is weighted conformal, which assumes P(Y|X) does not change. Theme 4 indicates that in turning the wear mechanism, and therefore P(VB | signal), may change with speed. If so, the repair should fail exactly in the case of interest.
- **Turning VB is open, but only within the search.** No record in the searched corpus holds out a whole speed level and reports coverage. This rests on rate-limited searches. The OOD subset in [tavares2026integration]<!--ref:tavares2026integration--><!--anchor:section:abstract--> is about 38 studies (SYNTHESIS ARITHMETIC: 0.311 × 122 ≈ 38). It has not been checked for turning held-out-speed designs (see R7).

### Theme 2. The VB label is a measurement, and its spread is the same order as the margins being claimed

**Evidence strength.** Moderate for turning magnitudes: several FT reads, but each covers only one variance component. Emerging for consequences: the only evidence is milling segmentation.

**Sources.** 30 in total: 15 turning, 11 milling or gear, 4 of unknown process.

**Turning evidence.**
- **Reader.** [daicu2022methodology]<!--ref:daicu2022methodology--><!--anchor:none:--> (repo card, claim C34): six trained operators on one microscope differed by up to 68 µm at a single location and by 8 µm between operator means. Lit-E notes that averaging along the edge cut reader spread about 8×.
- **Remount.**
  - [xiang2026optical]<!--ref:xiang2026optical--><!--anchor:none:--> (repo card, claim C45) reported SDs of 4.8, 6.1, 1.7, 2.2, 12.5 and 12.0 µm as cutting length increased. These come from three repeats per point on one tool, and the abstract and body disagree on the lower endpoint.
  - Its precursor [xiang2025optomechatronic]<!--ref:xiang2025optomechatronic--><!--anchor:section:abstract--> reported about 6 µm on a reference sphere, not on a worn land.
- **Same-pose capture.** [sun2018onmachine]<!--ref:sun2018onmachine--><!--anchor:section:Table-2--> found SD 0.008 mm over 10 captures of one insert at 0.007 mm/px. This is a "wear amount", not ISO VB, with no external reference.
- **Agreement between instruments.** [sassi2022invision]<!--ref:sassi2022invision--><!--anchor:section:4--> found agreement within ±3 µm (preliminary) and ±5.2 µm (redesigned) between an in-machine and a bench microscope. These are bounds on observed differences, not standard uncertainties.
- **Unsupported claim.** [saidi2025stellite]<!--ref:saidi2025stellite--><!--anchor:section:2.3--> claims ±2 µm repeatability and ±5% uncertainty with no derivation, and contradicts itself on maximum versus average VB.
- **Named but not quantified.**
  - [seemann2026challenges]<!--ref:seemann2026challenges--><!--anchor:quote:no%20calibrated%20flank%20wear%20width%20values%20were%20available--> states that no calibrated VB was available.
  - [schibsdat2026heightmaps]<!--ref:schibsdat2026heightmaps--><!--anchor:section:abstract--> calls manual measurement error-prone.
  - [elbah2025deeptransfer]<!--ref:elbah2025deeptransfer--><!--anchor:section:abstract--> sets class boundaries on VB with no stated reading uncertainty.
- **Public turning labels are processed.**
  - Vicomtech VB is interpolated linearly between inspections, and measured-point flags are not released (lit-D T2; repo card [debarrena2023brnn]<!--ref:debarrena2023brnn--><!--anchor:none:-->).
  - ExtraDrey `VB_Max` comes from a machine-vision program (lit-D T1, 10.15480/882.17237).
  - Lit-D records that the repo's own `knowledge/reviews/public_benchmark.py` uses the Vicomtech CSV. **The repo's public benchmark is therefore scored partly against interpolated targets.**
- **Measuring perturbs the process.** In [pereira2009interruptions]<!--ref:pereira2009interruptions--><!--anchor:section:Table-4.15--> the insert was removed at every measurement. Mean life by number of stops:

  | Stops (approx.) | Mean life (s) |
  |---:|---:|
  | 11 | 1,095 |
  | 5 | 925 |
  | 3 | 802.5 |
  | 2 | 686.4 |

  **More stops gave longer measured life**, in one condition. The author attributes this to cooling.
- **Public turning image resources with repeat structure.**
  - [nouioua2026telecentric]<!--ref:nouioua2026telecentric--><!--anchor:section:record-description-->: repeated captures under varied illumination at 4.8 µm/px. The number of annotators is UNKNOWN.
  - Brili & Ghavi image set (lit-D T4, 10.5281/zenodo.19239342): 104 inserts and 277 images, with VBmax and a 4-class rating by two experts (README level).

**Milling and other evidence.**
- **Benchmark labels are smoothed or interpolated.**
  - [ting2026crosstool]<!--ref:ting2026crosstool--><!--anchor:quote:would%20likely%20be%20larger%20against%20raw%20per-pass%20readings--> found that PHM 2010 VB never decreases across 2,826 transitions, with residual SD 0.003–0.24 µm. Ting says this is two to three orders below optical repeatability.
  - [vonhahn2022bestpractices]<!--ref:vonhahn2022bestpractices--><!--anchor:none:--> interpolated the UC Berkeley VB and used operator tool-change labels.
  - [turin2026leakagesafe]<!--ref:turin2026leakagesafe--><!--anchor:none:--> found a relabelled class target and one corrupted cut.
  - In [park2026expertlabels]<!--ref:park2026expertlabels--><!--anchor:section:abstract-->, microphone clipping alone ranked the expert labels at AUC 0.985.
- **Magnitudes.**
  - [yoshida2026mcol]<!--ref:yoshida2026mcol--><!--anchor:section:Table-4-->: sample pose SDs of 4.38 and 5.04 µm, with readings at 84.0–93.4% of the reference.
  - [holst2025segmentation]<!--ref:holst2025segmentation--><!--anchor:none:-->: automated-versus-manual MAE of 30 µm uncleaned and 12 µm cleaned.
  - [kamratowski2025gear]<!--ref:kamratowski2025gear--><!--anchor:section:abstract--> (gear): 7.99 and 19.95 µm.
- **Consequences.**
  - In [bilal2024annotation]<!--ref:bilal2024annotation--><!--anchor:section:Tables-A1-A2-->, annotator expertise moved TiN wmIoU from 0.7369 to 0.6125. This is segmentation only, with no VB and no ranking test.
  - [pan2026masklennet]<!--ref:pan2026masklennet--><!--anchor:section:2.1.3--> declines an equivalence claim at MAE 10.2 µm because no GR&R was archived.
  - [ahangar2026trustworthy]<!--ref:ahangar2026trustworthy--><!--anchor:section:6.21--> attributes an 85.5 µm worn-region floor to data adequacy and runs no label-noise test.
- **Manual reading treated as truth.**
  - [makhesana2025comparative]<!--ref:makhesana2025comparative--><!--anchor:section:abstract--> and [westphal2022automation]<!--ref:westphal2022automation--><!--anchor:section:abstract--> score their methods against manual readings.
  - [treiss2021uncertainty]<!--ref:treiss2021uncertainty--><!--anchor:quote:a%20perfect%20human%20segmentation--> assumes a perfect human annotator.
  - [ravshanov2026propagation]<!--ref:ravshanov2026propagation--><!--anchor:quote:computational%20and%20synthetic%20experiments%20rather%20than--> propagates error synthetically into loads, not into labels.

**Synthesis.**
- **(a) The magnitudes are not one number, and the label definition is a moderator.** By component, turning gives roughly:

  | Component | Approximate size |
  |---|---|
  | Same-pose capture | about 1 px |
  | Remount | about 2–12 µm SD |
  | Difference between reader means | about 8 µm |
  | Local difference between readers | up to 68 µm |

  VBmax and local readings inherit the reader spread at the 68 µm scale. Mean VB_B benefits from averaging along the edge. Datasets that label with VBmax (ExtraDrey `VB_Max`, Brili VBmax) therefore carry the noisier definition. This rests on one turning source (Daicu), so it is Emerging.
- **(b) Validation against a manual reading is bounded by that reading's own spread.** The field validates automated VB methods against manual readings. Turning metrology shows a manual reading spreads by several µm or more. So agreement claims of a few µm cannot be interpreted without a GR&R of the reference, which is exactly what [pan2026masklennet]<!--ref:pan2026masklennet--><!--anchor:section:2.1.3--> concedes.
- **(c) Post-processing turns the scored target into a model output.** Smoothed PHM 2010 labels (milling) and interpolated Vicomtech labels (turning) are both examples. The signature is a residual SD far below optical repeatability. This gives K1 a sharp, falsifiable diagnostic.
  - If labels are single raw readings with independent error, then observed RMSE² ≈ true RMSE² + σ_L² (lit-E §3, errors-in-variables).
  - A reported RMSE below σ_L therefore implies one of: averaged, smoothed or interpolated scoring labels; leakage; or a σ_L smaller than the instrument class suggests.
- **(d) Structured noise is the open question.** Independent noise is textbook. The open empirical question is structured noise: by wear stage, by reader bias, and by deposits. Turning evidence for stage dependence is a single three-repeat series (R2, §7.3).
- **(e) Measurement is an intervention.** The inspection protocol can change the trajectory it labels ([pereira2009interruptions]<!--ref:pereira2009interruptions--><!--anchor:section:Table-4.15-->). This rests on one thesis, one condition and small replicates, so it is Emerging.

### Theme 3. Diagnostic cuts: the mechanism is anticipated, its value is unmeasured, and the probe perturbs the process

**Evidence strength.** Moderate that the mechanism is anticipated: one patent read in full through machine translation, others at snippet level, and turning academic precedent at repo-card level. Weak that the benchmark is open.

**Sources.** 20 in total: 12 turning, 6 patents, 2 milling.

**Turning evidence.**
- **Repo-screened records with no campaign citekey (Appendix A).**
  - Moriwaki 2004 (10.1299/jsmec.47.933): an extra cycle with feed modulation, calculated VB, and two speeds in Fig. 9.
  - Kisel 2025 (10.17212/1994-6309-2025-27.4-194-205): a test cut that gives wear intensity.
  - Koren 1991 (10.1115/1.2896379): speed held constant in experiments.
  - Kaye 1993/1995 (1995: 10.1016/0890-6955(94)E0031-D): passive sensing, per the repo card.
- **Sampled industrial extra pass.** [fili2009pruefschnitt]<!--ref:fili2009pruefschnitt--><!--anchor:quote:almost%20cycle-time%20neutral--> sends a test tool along every 20th or 50th part. The check is dimensional, not VB.
- **Intermittent vision fused with force.** [park1993observer]<!--ref:park1993observer--><!--anchor:section:abstract-->.
- **Passive normalisation.** [youn2000static]<!--ref:youn2000static--><!--anchor:section:abstract-->, [lutz2021batch]<!--ref:lutz2021batch--><!--anchor:section:4--> (three of nine runs deviated) and [sukvittayawong1991force]<!--ref:sukvittayawong1991force--><!--anchor:section:abstract-->.
- **Active excitation, used for machinability.** [giraudeau2007frequency]<!--ref:giraudeau2007frequency--><!--anchor:section:abstract-->.
- **"When to inspect"** exists only as a retrospective replay with class labels: [bull2019active]<!--ref:bull2019active--><!--anchor:section:4.1-->.
- **A reference cut in a public dataset.** [sahu2026taptest]<!--ref:sahu2026taptest--><!--anchor:section:record-description--> contains a "Kc reference cut" and tap tests, with no VB. Lit-D adds a provenance caution.

**Patents.**
- [yoshino2010twospeed]<!--ref:yoshino2010twospeed--><!--anchor:section:claim-1-->: cuts at speed 1 and at a preset speed 2 on the same tool, and flags wear when the dominant frequencies agree. Output is binary. The main embodiment is a machining centre, read through machine translation.
- [nagasue2019testworkpiece]<!--ref:nagasue2019testworkpiece--><!--anchor:none:--> and [avantec2020testmachining]<!--ref:avantec2020testmachining--><!--anchor:none:--> (both snippet level) compare a test-workpiece cut with a new-tool reference. Werthwein WO2023036828A1 (repo-screened) does the same.
- Closeness-1 items: [ishida2020testmachining]<!--ref:ishida2020testmachining--><!--anchor:none:-->, [fanuc_us5568028]<!--ref:fanuc_us5568028--><!--anchor:none:-->, [nakamuratome1994testload]<!--ref:nakamuratome1994testload--><!--anchor:none:-->.

**Milling.**
- [liu2020calibration]<!--ref:liu2020calibration--><!--anchor:section:abstract-->: references built from tools of known wear.
- [ritou2006versatile]<!--ref:ritou2006versatile--><!--anchor:section:abstract-->: process-based indicators are unreliable in transient cuts.
- Lim 2026 (repo-screened): self-referencing.

**Synthesis.**
- **What survives is a measurement, not a mechanism.** Lit-B's elements E1–E4 are each present in prior art. The E2 + E3 + E6 combination was not found. What survives is the value of the reference observation at held-out speeds (E6) and its cost (E7).
  - Patents rarely report validation numbers. They threaten the mechanism claim, which is already conceded, more than the benchmark claim.
  - For "first benchmark", the bigger risk is academic recall: Elsevier abstracts were withheld and Semantic Scholar returned 429.
- **The probe perturbs the process (cross-theme).** Three turning-relevant sources bear on whether a short excursion leaves later wear unchanged:
  - [pereira2009interruptions]<!--ref:pereira2009interruptions--><!--anchor:section:Table-4.15-->: stops lengthen measured life.
  - [memarianpour2021initial]<!--ref:memarianpour2021initial--><!--anchor:section:Table-3-->: 4 s at 25 or 65 m/min at the start moved VBmax at 46 s from 0.4412 mm to 0.3393 or 0.6373 mm (IN718, two repeats, SEM VBmax).
  - [chen1988rapid]<!--ref:chen1988rapid--><!--anchor:section:abstract-->: its rapid wear test implicitly assumes that speed can be switched on one edge without history effects (process UNKNOWN).

  Okuma's diagnostic likewise assumes the second cut is benign. **The A/B design cannot be separated from the additivity question in Theme 4.** If wear depends on history, cut B contaminates the A trajectory. If wear is additive, B is just extra exposure. Either way, any K10 study must measure it.
- **The simulated gain is too small to resolve.** The repo's simulated pairing gains (+0.879 and −0.116 µm, RESEARCH-LOG iteration 0) are below every turning repeatability component reported, which start at about 2 µm. A real effect that size could not be resolved with single readings on a handful of inserts (threats S1 and C2).

### Theme 4. Physics, state-space and Bayesian tool-life models: the architecture exists, calibration is unshown, and whether VB is a sufficient state is open

**Evidence strength.** Strong that the architectures exist in turning. Moderate in milling and Emerging in turning that probabilistic wear predictions under-cover when the unit shifts. Weak and mixed on additivity.

**Sources.** 24 in total: 16 turning (including 5 repo-screened), 3 milling or drilling, 5 of unknown process.

**Turning evidence.**
- **Observer plus intermittent vision.** [parkulsoy1993theory]<!--ref:parkulsoy1993theory--><!--anchor:section:abstract--> and [parkulsoy1993experiment]<!--ref:parkulsoy1993experiment--><!--anchor:section:abstract--> cover constant and time-varying conditions. Conditions were restricted to satisfy the observer's assumptions, and no intervals are reported.
- **Filters that report covariance but no calibration.**
  - [niaki2016ekf]<!--ref:niaki2016ekf--><!--anchor:section:abstract-->: state uncertainty falls until about 200–250 µm, then rises.
  - [sadhukhan2021ukf]<!--ref:sadhukhan2021ukf--><!--anchor:section:abstract-->.
  - [leonardi2026kalman]<!--ref:leonardi2026kalman--><!--anchor:section:record-description-->: one condition, four replicates.
  - [wang2021pf]<!--ref:wang2021pf--><!--anchor:section:abstract-->.
- **Inspection-anchored observer.** [nouioua2026observer]<!--ref:nouioua2026observer--><!--anchor:section:record-description--> anchors wear on the latest inspection and adds a force- and Archard-based increment. Comparators are a Kalman filter re-initialised at each inspection and GPR. Protocols are leave-one-edge-out at four inspection cadences. Coverage is UNKNOWN, and the manuscript was not located.
- **Bayesian tool life.**
  - [karandikar2014bayes]<!--ref:karandikar2014bayes--><!--anchor:section:Table-2--> predicts time to a 0.4 mm flank-wear width. Its prediction speeds also appear in the update set, and it reports no coverage. INFERENCE (lit-C): if the second Table 2 number is the predictive SD, 2 of 4 held-out tests fall outside a nominal 95% band.
  - [karandikar2013rul]<!--ref:karandikar2013rul--><!--anchor:section:4--> used a linearly interpolated prior of N(21, 2) passes, against observed lives of 16 and 17 passes. INFERENCE (lit-C): both papers probably come from one experimental campaign.
  - [wang2023cognitive]<!--ref:wang2023cognitive--><!--anchor:section:abstract--> probably reuses those data, and [gao2021approximate]<!--ref:gao2021approximate--><!--anchor:section:abstract--> is a further Bayesian reliability variant.
- **History and additivity.**
  - [memarianpour2021initial]<!--ref:memarianpour2021initial--><!--anchor:section:Table-3-->, INFERENCE (lit-C): under identical conditions between 4 and 8 s, VBmax increments were 0.105, 0.009 and 0.051 mm for the reference, 25 m/min and 65 m/min starts. That is hard to reconcile with any rate law that depends only on the VB state. Certainty is low.
  - [memarianpour2020initial]<!--ref:memarianpour2020initial--><!--anchor:section:abstract-->: the initial wear mechanism (adhesion) depends on Vc and f.
  - Repo-screened records with no campaign citekey:
    - Jemielniak 1985 (claim C146): speed sequence affects crater depth rate.
    - Pálmai 2014: a non-linear damage model.
    - Abeni 2025 (claims C122 and C138): small nonlinear effects, with unequal exposure.
    - Albertelli 2022: tool life under spindle-speed variation predicted within 6%; model type UNKNOWN.
    - Stemmer 2025: holds out a feed, not a speed.
- **Negative example.** [zhuang2021digital]<!--ref:zhuang2021digital--><!--anchor:section:4.1--> uses uncalibrated Usui and Takeyama–Murata constants, with no validation.

**Milling, drilling and unknown process.**
- [ponce2026drilling]<!--ref:ponce2026drilling--><!--anchor:section:abstract--> (drilling): a hierarchical Bayesian latent-wear model that handles missing direct measurements and is tested on unseen conditions.
- [bernini2024hybrid]<!--ref:bernini2024hybrid--><!--anchor:section:abstract--> (process UNKNOWN): a particle filter on direct VB, trained on one run and validated on four at other conditions.
- [laakso2019logit]<!--ref:laakso2019logit--><!--anchor:section:abstract-->, [zawada2026stochastic]<!--ref:zawada2026stochastic--><!--anchor:section:abstract--> and [moliner2021scarce]<!--ref:moliner2021scarce--><!--anchor:section:abstract--> (roughness target).
- Milling physics-informed ML: [chen2026pinn]<!--ref:chen2026pinn--><!--anchor:section:abstract--> and [pashmforoush2025milling]<!--ref:pashmforoush2025milling--><!--anchor:section:abstract-->.

**Synthesis.**
- **No architecture novelty is left.** The observer was published in 1993, Bayesian Taylor updating in 2013–2014, and the hierarchical latent-wear model with missing measurements in 2026 (drilling). What no record read shows is **calibration**: the coverage of these models' intervals in turning. That matches Theme 1, where the only coverage studies are milling, or turning without a speed holdout.
- **A convergent but weak signal.** Three independent sources indicate that probabilistic wear predictions under-cover when the test unit differs from the calibration unit: [huynh2026conformal]<!--ref:huynh2026conformal--><!--anchor:none:-->, [smakova2026protocol]<!--ref:smakova2026protocol--><!--anchor:none:-->, and the lit-C inference from [karandikar2014bayes]<!--ref:karandikar2014bayes--><!--anchor:section:Table-2-->. The first two are milling. The turning leg is four tests from one campaign, read through an inference about notation, so it is Emerging.
- **Is VB a sufficient state? (INDEPENDENT JUDGEMENT)** If the Memarianpour inference holds, the same VB reached by different histories grows at different rates. If that generalises beyond the initial wear of IN718, it undermines three things at once:
  1. VB-state-only observers (Park & Ulsoy, Nouioua);
  2. Miner-type additivity;
  3. the assumption that a B cut is "measurement only".

  This is the most consequential unresolved physical question in the corpus. Its evidence is a single two-repeat table in an alloy prone to built-up edge.

### Theme 5. Public turning data lack replication at the insert level, for structural reasons

**Evidence strength.** Moderate. The Zenodo, DataCite and Kaggle searches completed. IEEE DataPort file contents, supplementary files and data "on request" were not covered.

**Sources.** 22 turning and 15 milling datasets in lit-D, plus the data papers.

**Turning evidence.**
- **ExtraDrey** (T1, 10.15480/882.17237): only one speed cell has 3 or more parent tools. `VB_Max` comes from machine vision. Sensors are force, acceleration, AE and temperature, with no cheap or controller channel. Raw archives are incomplete, per the repo audit.
- **Vicomtech** (T2; [debarrena2023brnn]<!--ref:debarrena2023brnn--><!--anchor:none:-->): 13 tools, undocumented conditions, interpolated VB, and 1-s statistics only.
- **Nouioua records** ([nouioua2026telecentric]<!--ref:nouioua2026telecentric--><!--anchor:section:record-description-->, [nouioua2026observer]<!--ref:nouioua2026observer--><!--anchor:section:record-description-->): images, or derived features for three edges. Raw data are on request.
- **Paired dynamometer and cheap sensors without wear labels:** [mitrovic2025sound]<!--ref:mitrovic2025sound--><!--anchor:none:-->, [denkena2026timeseries]<!--ref:denkena2026timeseries--><!--anchor:none:-->, [diazsalamanca2024turning]<!--ref:diazsalamanca2024turning--><!--anchor:section:abstract--> and CETIM XQuality (T10).
- **Unusable for other reasons:** T12 has pre-worn levels only, T16 is embargoed, T17 is restricted, T21 was deleted, and T22 was excluded for lack of provenance.

**Milling evidence.** LUH multi-machine (M7) has a dynamometer plus drive signals, but a single parameter set. PHM 2010 and NASA milling (VB measured at irregular intervals) remain the usual benchmarks.

**Synthesis.**
- **The S1 problem is structural.** Across 22 turning datasets, the replication a whole-speed holdout needs exists in only one speed cell. This is Theme 1's gap seen from the data side, and it explains why turning evaluation lags milling: replicated speed levels are not available.
- **Any coverage claim must bring its own data.** A turning study that claims coverage under a speed holdout has to generate replicated data. A release with raw synchronised signals, declared conditions, replicate inserts per speed and flagged measured VB would be a narrow by-product contribution.
- **A K2 route that candidates-v1 does not use (INDEPENDENT JUDGEMENT).** Image-only resources could supply cheap, high-count units for the reader and illumination components of K2 with no lathe time:
  - T4, with two experts' ratings;
  - T5, with repeated captures;
  - ExtraDrey's microscope images from three views.

  Three caveats apply:
  1. T5's pixel scale (4.8 µm/px) is comparable to the effects of interest, so quantisation (K1's rival R3) must be modelled.
  2. The remount component still needs physical inserts.
  3. ExtraDrey's known problem is aligning sensor archives with labels (repo M13). Whether its images align with its labels is UNCERTAIN.

### Theme 6. Low-cost versus reference sensing: the comparison exists, but wear-tied retention under a speed shift does not

**Evidence strength.** Moderate that cheap-versus-reference comparisons exist in turning. Weak that wear-tied retention under a speed shift is open, because the closest records are unread.

**Turning evidence.**
- **Substitute or embedded sensing.** [denkena2020feeling]<!--ref:denkena2020feeling--><!--anchor:quote:can%20compete%20with%20a%20force%20dynamometer%2C%20especially%20for%20roughing%20operations--> reports that a force-sensing machine component can compete with a dynamometer, especially in roughing. See also [denkena2021stock]<!--ref:denkena2021stock--><!--anchor:section:abstract--> and [panesso2025printed]<!--ref:panesso2025printed--><!--anchor:section:abstract-->.
- **Single-rig sensor ranking.** [kuntoglu2020sensorial]<!--ref:kuntoglu2020sensorial--><!--anchor:section:abstract--> ranks five sensors on a Taguchi L9, from force at 97.8% down to current at 74.6%.
- **Case-dependence.** [kossakowska2021suitability]<!--ref:kossakowska2021suitability--><!--anchor:quote:no%20SF%20is%20always%20related%20to%20the%20tool%20wear--> finds that no signal feature is always related to wear.
- **Low-cost and internal signals.** [bergs2021internal]<!--ref:bergs2021internal--><!--anchor:section:abstract--> (R²prog 63.82%), [failing2023lowcost]<!--ref:failing2023lowcost--><!--anchor:section:abstract--> (a EUR 170 system, 88%) and [steckel2024ultrasonic]<!--ref:steckel2024ultrasonic--><!--anchor:section:abstract--> (a single insert).
- **Repo-screened.** [kim2024smartphone]<!--ref:kim2024smartphone--><!--anchor:none:--> and [schibsdat2026sensorvergleich]<!--ref:schibsdat2026sensorvergleich--><!--anchor:none:-->.

**Milling evidence.** [schueller2022generalizability]<!--ref:schueller2022generalizability--><!--anchor:quote:Changes%20in%20cutting%20speed%20were%20found%20to%20display%20a%20large%20effect%20on%20model%20performance-->, [huang2026crosscondition]<!--ref:huang2026crosscondition--><!--anchor:section:abstract--> (channel ablation under transfer, apparently one run per condition) and [sun2022transducer]<!--ref:sun2022transducer--><!--anchor:section:abstract-->.

**Synthesis.**
- **Three sources converge.** Case-dependence (Kossakowska), a single-rig ranking with little replication (Kuntoğlu), and speed shift as the hardest transfer (Schueller, milling) all point the same way: sensor rankings are conditional, and they are not replicated at insert level.
- **K7 is not an independent desk option.** A turning test needs a lathe, a dynamometer and replicated inserts per speed, which is the K10 rig. K7 is therefore a secondary analysis of a lab study.
- **Pilot only.** Mitrović's T7 set supports only a pipeline pilot with no wear labels.

### 2.7 Cross-theme integration (critical interpretive synthesis)

Every candidate tests one of three linking assumptions that TCM evaluation relies on. The corpus contests all three.

| Link | Assumption | Corpus evidence against it | Candidates that test it |
|---|---|---|---|
| Label → true wear | A single reading equals the truth within the claimed margin | Theme 2 magnitudes; smoothed or interpolated labels (Ting, Vicomtech); Pan's refused equivalence claim | K1, K2, K8 |
| Calibration set → test set | Units are exchangeable | Theme 1 milling under-coverage and ranking reversal; the Karandikar inference | K3 (as a control), K4, K5 |
| Exposure history → current state | VB is a sufficient state and wear is additive | The Memarianpour inference; Jemielniak; Pálmai; Pereira | K9, K10, the additivity gap |

**INDEPENDENT JUDGEMENT.** The current A/B premise (K10) silently assumes all three links: that labels resolve a gain of about 1–5 µm, that a held-out speed becomes exchangeable after normalisation, and that cut B is benign. Each is contested in this corpus. That, more than combination novelty (threat N1), is why K10 is weak as a headline.

---

## 3. Evidence conflicts and how they resolve

| ID | Conflict | Side A | Side B | Resolution | Status |
|---|---|---|---|---|---|
| R1 | **How large is VB label uncertainty?** | ±2 µm claimed ([saidi2025stellite]<!--ref:saidi2025stellite--><!--anchor:section:2.3-->); ±3 to ±5.2 µm between instruments ([sassi2022invision]<!--ref:sassi2022invision--><!--anchor:section:4-->); residual SD 0.003–0.24 µm in PHM 2010 labels ([ting2026crosstool]<!--ref:ting2026crosstool--><!--anchor:quote:would%20likely%20be%20larger%20against%20raw%20per-pass%20readings-->, milling) | Remount SD up to 12.5 µm ([xiang2026optical]<!--ref:xiang2026optical--><!--anchor:none:-->); up to 68 µm locally between readers ([daicu2022methodology]<!--ref:daicu2022methodology--><!--anchor:none:-->); 30 µm uncleaned ([holst2025segmentation]<!--ref:holst2025segmentation--><!--anchor:none:-->, milling) | **Reconcilable.** These are different quantities: an underived claim, a range between instruments, the residual of a smoothed series, a remount SD, a local reader maximum, and a method-versus-manual error that includes contamination. For mean VB in turning, a defensible working band is about 2–12 µm remount SD plus about 8 µm between reader means, used component by component and never pooled. The PHM 2010 residual measures smoothing, not repeatability. No one has measured the combined budget (reader × remount × stage × deposit). | Resolved by component. The combined budget is **unresolved**, and that is the reason for K2. |
| R2 | **Does label spread grow with wear?** | Yes: remount SDs 4.8, 6.1, 1.7, 2.2, 12.5 and 12.0 µm as cutting length increased ([xiang2026optical]<!--ref:xiang2026optical--><!--anchor:none:-->) | Same-pose SD of 8 µm at a large wear amount of 1.294 mm ([sun2018onmachine]<!--ref:sun2018onmachine--><!--anchor:section:Table-2-->) | **Partly reconcilable.** These are different components (remount against capture), and Sun's quantity is not ISO VB. The Xiang series does not establish a trend. SYNTHESIS ARITHMETIC: with 2 degrees of freedom per point and a normal model, the 95% interval for an SD runs from about 0.52s to 6.3s. So 1.7 µm spans about 0.9–10.7 µm and 12.5 µm spans about 6.5–79 µm. The intervals overlap, and the series is not monotone. | **Unresolved.** Stage dependence is a hypothesis for K2 to test, not a premise. |
| R3 | **Is wear additive under a speed change (turning)?** | Near-additive: Abeni 2025, "small nonlinear effects" (repo claims C122 and C138); Albertelli 2022, tool life under spindle-speed variation within 6% (both repo-screened, no campaign citekey) | Not additive: Jemielniak 1985, sequence affects crater rate (claim C146); Pálmai 2014, non-linear damage model (repo-screened); [memarianpour2021initial]<!--ref:memarianpour2021initial--><!--anchor:section:Table-3-->, where 4 s at a different speed moved VBmax at 46 s from 0.4412 to 0.3393 or 0.6373 mm | **Conditional, but not separable with current data.** The candidate moderators are wear mode (crater for Jemielniak, flank or life for the others), stage (initial for Memarianpour, later for Abeni), material (IN718 with built-up edge, against steels), and design (Abeni gives unequal exposure and no matched terminal inspection; Albertelli's model type is UNKNOWN). Each study differs on all four, so the moderators are perfectly confounded. | **Flagged unresolved.** This is the gap a matched AB-versus-BA design would close (G9). |
| R4 | **Are interval coverages near nominal under a tool holdout?** | Turning: 90–95% ([pusmajurado2026fewshot]<!--ref:pusmajurado2026fewshot--><!--anchor:none:-->) | Milling: 0.880 at 90% ([huynh2026conformal]<!--ref:huynh2026conformal--><!--anchor:none:-->); whole-life coverage of 44% row-wise and 75% grouped ([smakova2026protocol]<!--ref:smakova2026protocol--><!--anchor:none:-->); turning roughness 73% against 90% (same paper) | **Reconcilable, through Smakova's own within-study contrast** (92% marginal against 75% whole-life). Per-inspection marginal coverage can be near nominal while per-tool simultaneous coverage fails. The calibration designs differ (tool-grouped cross-conformal against row-wise or quantile-forest), and so do sample sizes: Pusma Jurado runs one test per factorial cell. | **Resolved conditionally.** Any K4 or K5 claim must report both marginal and simultaneous coverage. |
| R5 | **How damaging is a condition shift?** | LOCO raised VB error by only 4–11% ([smakova2026protocol]<!--ref:smakova2026protocol--><!--anchor:none:-->, NASA milling) | Speed shifts had a "large effect" ([schueller2022generalizability]<!--ref:schueller2022generalizability--><!--anchor:quote:Changes%20in%20cutting%20speed%20were%20found%20to%20display%20a%20large%20effect%20on%20model%20performance-->, milling) | **Reconcilable.** The moderator is which factor shifts. NASA cases vary depth of cut, feed and material (lit-D M2), not speed. | Resolved conditionally. Both sources are milling, so this does not transfer to turning. |
| R6 | **Which direction is the Pereira inspection-stop effect?** | RESEARCH-LOG, angle B entry: "fewer measurement stops raised mean tool life by up to about 37%" | [pereira2009interruptions]<!--ref:pereira2009interruptions--><!--anchor:section:Table-4.15-->, as recorded in lit-B: 1,095 s with about 11 stops down to 686.4 s with 2 stops. **Fewer stops gave shorter life.** | **A log error.** SYNTHESIS ARITHMETIC: (1095 − 686.4) / 1095 ≈ 37%, a fall relative to the 11-stop arm. Relative to the 2-stop arm, the 11-stop life is about 60% longer. The direction matters because it sets the sign of the bias in any design with unequal stops. The source caveats still apply: small replicates, a partly garbled table, one condition, and an MSc thesis. | **Resolved against the log.** Whether to correct the log is the caller's decision; I did not edit it. |
| R7 | **Is a whole-speed holdout in turning really absent?** | Not found (lit-A §4b; lit-C §3a). [schwarz2026wavelet]<!--ref:schwarz2026wavelet--><!--anchor:quote:concern%20generalization%20to%20unseen%20cutting%20edges%2C%20not%20to%20unseen%20cutting%20conditions--> states its own limit. | [tavares2026integration]<!--ref:tavares2026integration--><!--anchor:section:abstract-->: 31.1% of 122 studies did explicit OOD testing, about 38 studies (SYNTHESIS ARITHMETIC). Unread claims of novel-condition testing: [bernini2024hybrid]<!--ref:bernini2024hybrid--><!--anchor:section:abstract-->, shen2020multicondition and kim2026uda (Meta), and gultekin2026trustworthy (Meta). | **Not resolvable without full texts.** "Not found" is a statement about search coverage. Tavares's OOD subset is the most likely place for a turning held-out-speed study, yet the log used Tavares only against K1. | **Flagged unresolved.** This is a priority kill-check for K4 and K5 (§5). |
| R8 | **Is Okuma turning prior art?** | The log describes [yoshino2010twospeed]<!--ref:yoshino2010twospeed--><!--anchor:section:claim-1--> as cutting at two commanded speeds on the same worn tool. | Lit-B: the main embodiment is a machining centre, an NC lathe is only named as applicable, and the text was read through machine translation. | **Reconcilable.** The claim scope covers lathes, so it counts against novelty. It must not be cited as turning *evidence*. | Resolved |
| R9 | **What process is MATWI (Ahangar)?** | Lit-A: UNKNOWN, process not confirmed ([ahangar2026bias]<!--ref:ahangar2026bias--><!--anchor:section:abstract-->, preprint) | Lit-E: milling, from the FT of the published version ([ahangar2026trustworthy]<!--ref:ahangar2026trustworthy--><!--anchor:section:6.21-->). Lit-D M6 also lists MATWI under milling. | **Resolved as milling**, on the FT and the dataset inventory. The preprint's residual gap of 69–127 µm and the published floor of about 85 µm are consistent across versions. | Resolved. There are two citekeys for one work (Appendix A). |
| R10 | **Is the Karandikar turning evidence independent?** | Karandikar 2013 and 2014 are treated as two records. | INFERENCE (lit-C): identical setup dimensions, so probably one campaign. [wang2023cognitive]<!--ref:wang2023cognitive--><!--anchor:section:abstract--> appears to reuse the MS309 data. [karandikar2014bayes]<!--ref:karandikar2014bayes--><!--anchor:section:4.1--> also gives MS309 steel in its abstract but forged AISI 4137 in §4.1. | **Treat these as one evidence stream**, not three. | Resolved. Its weight in Theme 4 is reduced accordingly. |
| R11 | **What is the Sahu dataset DOI?** | Lit-B: 10.5281/zenodo.24282255 | Lit-D T20: 10.5281/zenodo.24282256. The README says "DOI will be assigned" and names no institution. | Probably a concept DOI against a version DOI. **UNVERIFIED.** | Flagged for the integrator |
| R12 | **What process is [bernini2024hybrid]<!--ref:bernini2024hybrid--><!--anchor:section:abstract-->?** | A web summary says turning (lit-A). | The abstract says only "cutting inserts", and the full text returned 403 (lit-A, lit-C). | Keep the process UNKNOWN. It must not be cited as turning evidence. | Resolved as UNKNOWN |
| R13 | **Does Smakova test conformal intervals under LOCO?** | The log's wording ("compares row-wise, grouped, LOCO and nested validation with conformal calibration") could be read as yes. | Lit-A: conformal intervals were evaluated only under leave-one-group-out, **not under LOCO** ([smakova2026protocol]<!--ref:smakova2026protocol--><!--anchor:none:-->). | A wording issue only. Coverage under a condition holdout is open even in milling. | Resolved |
| R14 | **Can the manual reading serve as truth?** | Methods scored against the manual reading as truth ([makhesana2025comparative]<!--ref:makhesana2025comparative--><!--anchor:section:abstract-->, [westphal2022automation]<!--ref:westphal2022automation--><!--anchor:section:abstract-->); a perfect annotator assumed ([treiss2021uncertainty]<!--ref:treiss2021uncertainty--><!--anchor:quote:a%20perfect%20human%20segmentation-->) | Readers differ ([daicu2022methodology]<!--ref:daicu2022methodology--><!--anchor:none:-->); annotator expertise changes scores ([bilal2024annotation]<!--ref:bilal2024annotation--><!--anchor:section:Tables-A1-A2-->, milling); equivalence is refused without GR&R ([pan2026masklennet]<!--ref:pan2026masklennet--><!--anchor:section:2.1.3-->, milling) | **Reconcilable.** Method-versus-manual agreement at the few-µm level is bounded by the spread of the reference reading, and it cannot be interpreted without a GR&R. | Resolved (Theme 2, point b) |
| R15 | **Are sensor rankings stable?** | A clear ranking on one rig, force 97.8% … current 74.6% ([kuntoglu2020sensorial]<!--ref:kuntoglu2020sensorial--><!--anchor:section:abstract-->) | No feature is always related to wear ([kossakowska2021suitability]<!--ref:kossakowska2021suitability--><!--anchor:quote:no%20SF%20is%20always%20related%20to%20the%20tool%20wear-->) | **Reconcilable.** One L9 rig with minimal replication, against a larger multi-case experiment. Rankings are conditional on the case. | Resolved |
| R16 | **Is threat C2 confirmed?** | RESEARCH-LOG angle E: the floors "confirm threat C2 for K10" | The floors come from other instruments (chromatic confocal, other microscopes), and the repo's microscope is unmeasured. The repo's comparison is a paired MAE difference on shared test labels. Independent label noise inflates both arms and attenuates MAE differences; it does not simply add to the difference. | **Over-read.** The floors raise the prior on C2 but do not confirm it. Confirmation needs the repo's own instrument to be measured, and the attenuation and variance of the paired MAE difference to be computed. | Resolved against the log's wording (§7.3) |

#### Cross-paper tension inventory (#262)

```yaml
cross_paper_tensions:
  - pair_id: CP-001
    paper_a: "daicu2022methodology"
    paper_b: "xiang2026optical"
    candidate_basis: "shared construct/outcome/measure"
    overlap_topic: "Size of turning VB label spread"
    a_finding: "Six operators: up to 68 um at one location, 8 um between operator means"
    a_evidence_pointer: "lit-E §3 Half A and §4 table, row Daicu 2022 (repo card, claim C34)"
    b_finding: "Remount SD 1.7-12.5 um across cutting length; three repeats per point; one tool"
    b_evidence_pointer: "lit-E §3 Half A and §4 table, row Xiang 2026 (repo card, claim C45)"
    pair_assessment: "conditional_difference"
    resolution_status: "resolved_in_synthesis"
    resolution_pointer: "synthesis.md > §3 Contradictions & Resolutions, row R1"
    scholar_confirmation: "pending"
  - pair_id: CP-002
    paper_a: "saidi2025stellite"
    paper_b: "xiang2026optical"
    candidate_basis: "shared construct/outcome/measure"
    overlap_topic: "Repeatability of optical VB readings in turning"
    a_finding: "Claims +/-2 um repeatability and +/-5% uncertainty with no derivation, n or coverage factor"
    a_evidence_pointer: "lit-E §2 row saidi2025stellite (FT, §2.3)"
    b_finding: "Remount SD up to 12.5 um at later wear"
    b_evidence_pointer: "lit-E §4 table, row Xiang 2026"
    pair_assessment: "conditional_difference"
    resolution_status: "resolved_in_synthesis"
    resolution_pointer: "synthesis.md > §3 Contradictions & Resolutions, row R1"
    scholar_confirmation: "pending"
  - pair_id: CP-003
    paper_a: "sassi2022invision"
    paper_b: "daicu2022methodology"
    candidate_basis: "shared construct/outcome/measure"
    overlap_topic: "Agreement of VB readings across instruments versus across readers"
    a_finding: "In-machine vs bench microscope within +/-3 um (preliminary) and +/-5.2 um (redesigned)"
    a_evidence_pointer: "lit-E §2 row sassi2022invision (FT, Ch. 4, Table 2)"
    b_finding: "Readers differ by up to 68 um locally"
    b_evidence_pointer: "lit-E §4 table, row Daicu 2022"
    pair_assessment: "conditional_difference"
    resolution_status: "resolved_in_synthesis"
    resolution_pointer: "synthesis.md > §3 Contradictions & Resolutions, row R1"
    scholar_confirmation: "pending"
  - pair_id: CP-004
    paper_a: "ting2026crosstool"
    paper_b: "xiang2026optical"
    candidate_basis: "agent-noted cross-cluster"
    overlap_topic: "Implied label noise of benchmark VB versus measured optical repeatability"
    a_finding: "Released PHM 2010 VB residual SD 0.003-0.24 um; no decreases in 2,826 transitions (milling)"
    a_evidence_pointer: "lit-A §2a row ting2026crosstool (FT of preprint v2)"
    b_finding: "Optical remount SD of several um in turning"
    b_evidence_pointer: "lit-E §4 table, row Xiang 2026"
    pair_assessment: "conditional_difference"
    resolution_status: "resolved_in_synthesis"
    resolution_pointer: "synthesis.md > §3 Contradictions & Resolutions, row R1"
    scholar_confirmation: "pending"
  - pair_id: CP-005
    paper_a: "xiang2026optical"
    paper_b: "sun2018onmachine"
    candidate_basis: "shared construct/outcome/measure"
    overlap_topic: "Whether measurement spread grows with wear stage"
    a_finding: "Remount SD 4.8, 6.1, 1.7, 2.2, 12.5, 12.0 um with increasing cutting length (n=3 each)"
    a_evidence_pointer: "lit-E §3 Half A, Xiang 2026"
    b_finding: "Same-pose SD 8 um at a 1.294 mm wear amount (10 captures, one insert)"
    b_evidence_pointer: "lit-E §2 row sun2018onmachine (FT, Table 2)"
    pair_assessment: "conditional_difference"
    resolution_status: "flagged_unresolved"
    scholar_confirmation: "pending"
  - pair_id: CP-006
    paper_a: "memarianpour2021initial"
    paper_b: "Abeni 2025 (repo-screened; claims C122/C138; no campaign citekey)"
    candidate_basis: "opposite finding direction"
    overlap_topic: "History dependence of turning wear under speed changes"
    a_finding: "4 s at a different initial speed moved VBmax at 46 s from 0.4412 to 0.3393 or 0.6373 mm (IN718)"
    a_evidence_pointer: "lit-C §2 row memarianpour2021initial (FT, Table 3) and §3(c)"
    b_finding: "Small nonlinear effects; reversed schedules with unequal exposure at the middle speed"
    b_evidence_pointer: "lit-C §3(c), Abeni Procedia 2025 (repo claims C122/C138)"
    pair_assessment: "contradiction"
    resolution_status: "flagged_unresolved"
    scholar_confirmation: "pending"
  - pair_id: CP-007
    paper_a: "Jemielniak 1985 (repo-screened; claim C146; no campaign citekey)"
    paper_b: "Albertelli 2022 (repo-screened; no campaign citekey)"
    candidate_basis: "opposite finding direction"
    overlap_topic: "Whether speed sequence or variation changes wear outcome"
    a_finding: "Speed sequence strongly affected crater depth rate on coated carbide"
    a_evidence_pointer: "lit-C §3(c), Jemielniak 1985 (repo claim C146)"
    b_finding: "Tool life under spindle-speed variation predicted within 6% by a generalised model (type UNKNOWN)"
    b_evidence_pointer: "lit-C §3(c), Albertelli 2022 (abstract level in repo)"
    pair_assessment: "conditional_difference"
    resolution_status: "flagged_unresolved"
    scholar_confirmation: "pending"
  - pair_id: CP-008
    paper_a: "pusmajurado2026fewshot"
    paper_b: "huynh2026conformal"
    candidate_basis: "shared construct/outcome/measure"
    overlap_topic: "Empirical interval coverage under tool holdout"
    a_finding: "Tool-grouped cross-conformal bands, 90-95% empirical coverage (turning)"
    a_evidence_pointer: "lit-A §4b row pusmajurado2026fewshot (repo card)"
    b_finding: "Quantile-forest conformal 0.880 at the 90% level under LOTO (milling)"
    b_evidence_pointer: "lit-A §2a row huynh2026conformal (FT)"
    pair_assessment: "conditional_difference"
    resolution_status: "resolved_in_synthesis"
    resolution_pointer: "synthesis.md > §3 Contradictions & Resolutions, row R4"
    scholar_confirmation: "pending"
  - pair_id: CP-009
    paper_a: "smakova2026protocol"
    paper_b: "pusmajurado2026fewshot"
    candidate_basis: "shared RQ subtopic"
    overlap_topic: "Conformal coverage on turning data"
    a_finding: "Row-wise intervals covered 73% against a 90% target for turning roughness"
    a_evidence_pointer: "lit-A §2a row smakova2026protocol (FT)"
    b_finding: "Tool-grouped bands covered 90-95% for turning VB"
    b_evidence_pointer: "lit-A §4b row pusmajurado2026fewshot (repo card)"
    pair_assessment: "conditional_difference"
    resolution_status: "resolved_in_synthesis"
    resolution_pointer: "synthesis.md > §3 Contradictions & Resolutions, row R4"
    scholar_confirmation: "pending"
  - pair_id: CP-010
    paper_a: "smakova2026protocol"
    paper_b: "schueller2022generalizability"
    candidate_basis: "shared construct/outcome/measure"
    overlap_topic: "Size of the error penalty under a condition shift"
    a_finding: "LOCO raised VB error 4-11% vs grouped CV (NASA milling)"
    a_evidence_pointer: "lit-A §2a row smakova2026protocol (FT)"
    b_finding: "Cutting-speed changes had a large effect; LOGO 92.4% vs 10-fold 98.9% (milling)"
    b_evidence_pointer: "lit-D §3 row schueller2022generalizability (Abs)"
    pair_assessment: "conditional_difference"
    resolution_status: "resolved_in_synthesis"
    resolution_pointer: "synthesis.md > §3 Contradictions & Resolutions, row R5"
    scholar_confirmation: "pending"
  - pair_id: CP-011
    paper_a: "karandikar2014bayes"
    paper_b: "pusmajurado2026fewshot"
    candidate_basis: "shared RQ subtopic"
    overlap_topic: "Reliability of probabilistic wear or tool-life predictions in turning"
    a_finding: "INFERENCE (lit-C): 2 of 4 held-out tests outside a nominal 95% band, if the Table 2 second value is the predictive SD"
    a_evidence_pointer: "lit-C §3(a) (FT, Table 2)"
    b_finding: "90-95% empirical coverage under tool holdout within factorial speed levels"
    b_evidence_pointer: "lit-A §4b and lit-C §3(a) (repo card, C164)"
    pair_assessment: "conditional_difference"
    resolution_status: "flagged_unresolved"
    scholar_confirmation: "pending"
  - pair_id: CP-012
    paper_a: "chen1988rapid"
    paper_b: "memarianpour2021initial"
    candidate_basis: "agent-noted cross-cluster"
    overlap_topic: "Whether switching speed on one edge leaves later wear unaffected"
    a_finding: "Wear readings at several speeds taken from different periods of one edge's life (implies history independence)"
    a_evidence_pointer: "lit-B §2 row chen1988rapid (Abs)"
    b_finding: "A 4 s excursion at the start changes later wear strongly (IN718)"
    b_evidence_pointer: "lit-C §2 row memarianpour2021initial (FT, Table 3)"
    pair_assessment: "conditional_difference"
    resolution_status: "flagged_unresolved"
    scholar_confirmation: "pending"
  - pair_id: CP-013
    paper_a: "bilal2024annotation"
    paper_b: "makhesana2025comparative"
    candidate_basis: "shared construct/outcome/measure"
    overlap_topic: "Whether the manual or expert reading can serve as ground truth"
    a_finding: "Annotator expertise moved best wmIoU 0.7369 to 0.6125 on TiN (milling)"
    a_evidence_pointer: "lit-E §2 row bilal2024annotation (FT, Tables A1-A2)"
    b_finding: "Machine-vision error vs manual 1.10-6.25%, treating manual as truth"
    b_evidence_pointer: "lit-E §2 row makhesana2025comparative (Abs)"
    pair_assessment: "conditional_difference"
    resolution_status: "resolved_in_synthesis"
    resolution_pointer: "synthesis.md > §3 Contradictions & Resolutions, row R14"
    scholar_confirmation: "pending"
  - pair_id: CP-014
    paper_a: "kuntoglu2020sensorial"
    paper_b: "kossakowska2021suitability"
    candidate_basis: "shared construct/outcome/measure"
    overlap_topic: "Stability of sensor informativeness for turning wear"
    a_finding: "Reliability ranking force 97.8% ... current 74.6% on one Taguchi L9 rig"
    a_evidence_pointer: "lit-D §3 row kuntoglu2020sensorial (Abs)"
    b_finding: "No signal feature is always related to tool wear"
    b_evidence_pointer: "lit-D §3 row kossakowska2021suitability (Abs)"
    pair_assessment: "conditional_difference"
    resolution_status: "resolved_in_synthesis"
    resolution_pointer: "synthesis.md > §3 Contradictions & Resolutions, row R15"
    scholar_confirmation: "pending"
  - pair_id: CP-015
    paper_a: "tavares2026integration"
    paper_b: "schwarz2026wavelet"
    candidate_basis: "agent-noted cross-cluster"
    overlap_topic: "Prevalence of unseen-condition testing"
    a_finding: "Explicit OOD testing in 31.1% of 122 physics-ML wear studies (turning and milling pooled)"
    a_evidence_pointer: "lit-C §2 row tavares2026integration (Abs)"
    b_finding: "Own turning results cover unseen edges only, not unseen conditions"
    b_evidence_pointer: "lit-A §2a and lit-C §2 rows schwarz2026wavelet (Abs)"
    pair_assessment: "no_material_conflict"
    resolution_status: "not_applicable"
    scholar_confirmation: "pending"
  - pair_id: CP-016
    paper_a: "ahangar2026bias"
    paper_b: "ahangar2026trustworthy"
    candidate_basis: "shared construct/outcome/measure"
    overlap_topic: "Worn-region error floor on MATWI (preprint vs published version)"
    a_finding: "Fusion MAE 30.9 um overall, 85.5 um worn region; residual gap 69-127 um"
    a_evidence_pointer: "lit-A §2a row ahangar2026bias (Abs)"
    b_finding: "Fusion MAE 30.9 um; worn-region floor about 85 um across six regressor families"
    b_evidence_pointer: "lit-E §2 row ahangar2026trustworthy (FT)"
    pair_assessment: "no_material_conflict"
    resolution_status: "not_applicable"
    scholar_confirmation: "pending"
  - pair_id: CP-017
    paper_a: "nouioua2026observer"
    paper_b: "parkulsoy1993experiment"
    candidate_basis: "shared RQ subtopic"
    overlap_topic: "Inspection-anchored or intermittently calibrated force-based wear observer in turning"
    a_finding: "Latest-inspection anchor plus force/Archard increments; four inspection cadences (description only)"
    a_evidence_pointer: "lit-C §2 row nouioua2026observer (Desc)"
    b_finding: "Adaptive observer intermittently calibrated by computer-vision VB, constant and time-varying conditions"
    b_evidence_pointer: "lit-C §2 row parkulsoy1993experiment (Abs)"
    pair_assessment: "no_material_conflict"
    resolution_status: "not_applicable"
    scholar_confirmation: "pending"
  - pair_id: CP-018
    paper_a: "bernini2024hybrid"
    paper_b: "schwarz2026wavelet"
    candidate_basis: "shared RQ subtopic"
    overlap_topic: "Whether unseen cutting conditions are tested"
    a_finding: "Particle filter adapts to wear trends at untested cutting parameters (process UNKNOWN)"
    a_evidence_pointer: "lit-A §2a and lit-C §2 rows bernini2024hybrid (Abs)"
    b_finding: "Turning results limited to unseen edges"
    b_evidence_pointer: "lit-C §2 row schwarz2026wavelet (Abs)"
    pair_assessment: "insufficient_overlap"
    resolution_status: "not_applicable"
    scholar_confirmation: "pending"
  - pair_id: CP-019
    paper_a: "sassi2022invision"
    paper_b: "sun2018onmachine"
    candidate_basis: "shared construct/outcome/measure"
    overlap_topic: "Precision of on-machine imaging in turning"
    a_finding: "In-machine vs bench microscope within +/-5.2 um"
    a_evidence_pointer: "lit-E §4 table, row sassi2022invision"
    b_finding: "Same-pose capture SD 8 um at 7 um/px"
    b_evidence_pointer: "lit-E §4 table, row sun2018onmachine"
    pair_assessment: "no_material_conflict"
    resolution_status: "not_applicable"
    scholar_confirmation: "pending"
```

**Coverage note.**
- **Corpus size.** About 170 records across the five lit files. Several records appear in two files, and I did not compute an exact de-duplicated count.
- **Candidate pairs considered.** 19, chosen because they share a construct or measure, share an RQ subtopic, report findings in opposite directions, or were linked across clusters by an agent.
- **Not checked exhaustively.** Pairs within the patent set; pairs between dataset records; pairs involving metadata-only records; pairs across lit-B's closeness-0 and closeness-1 items.
- **Limits of this scan.**
  - It is a scoped advisory scan, **not** complete pairwise contradiction detection. Pairs across neighbourhoods that were not surfaced may exist, and they are not claimed absent.
  - Bibliographic coupling was not available, because no reference lists were in context.
  - The scholar confirms each `resolution_pointer` and may flag further pairs.

---

## 4. Gap map

**Grading rule** (taken from the task brief and applied literally):
- **Weak:** the gap's existence rests on a search that hit rate limits, or on an unread full text that targets the gap.
- **Moderate:** the decisive searches completed; the closest work was read (FT or Abs) and confirms the gap; and no specific unread record targets the gap.
- **Strong:** everything required for moderate, plus a completed patent search and a completed cited-by chase from the closest work, with no unread high-risk record.

**Under this rule no gap is strong, and only G11 is moderate.** Every angle hit OpenAlex or Semantic Scholar rate limits.

| ID | Gap | Closest prior work (citekey) | What exactly is missing | Evidence the gap exists | Supports |
|---|---|---|---|---|---|
| G1 | Crossed measurement-system analysis of **mean VB** on turning inserts | [daicu2022methodology]<!--ref:daicu2022methodology--><!--anchor:none:--> (readers only); [xiang2026optical]<!--ref:xiang2026optical--><!--anchor:none:--> (remount only, n = 3, one tool); [sassi2022invision]<!--ref:sassi2022invision--><!--anchor:section:4--> (between instruments); milling analogue [yoshida2026mcol]<!--ref:yoshida2026mcol--><!--anchor:section:Table-4--> | Reader × remount × repeat × wear stage × deposit flag on the same inserts, with variance components and degrees of freedom, on low-cost optics, for both VB_B mean and VBmax | **Weak.** Lit-E's OpenAlex budget ran out and Semantic Scholar was throttled. García-Pérez 2023 (10.1016/j.jmsy.2023.03.005) and gultekin2026trustworthy are unread. Non-English literature was not searched. Partly offset by completed cited-by chases from Daicu (28) and García-Pérez (50 titles), none quantifying repeatability. No patent search was run. | **K2** (primary); K1 (input for the floor); K10 (margin) |
| G2 | **Structured** label error (stage-dependent, reader-biased, deposit-linked) changes turning model **rankings or replacement decisions**, beyond what errors-in-variables inflation predicts | [bilal2024annotation]<!--ref:bilal2024annotation--><!--anchor:section:Tables-A1-A2--> (milling segmentation); [pan2026masklennet]<!--ref:pan2026masklennet--><!--anchor:section:2.1.3--> (milling, gap stated); [seemann2026challenges]<!--ref:seemann2026challenges--><!--anchor:quote:no%20calibrated%20flank%20wear%20width%20values%20were%20available--> (turning, gap stated) | Any test of ranking stability or decision flips under measured structured noise in turning VB | **Weak.** The searches were rate-limited, and gultekin2026trustworthy and sun2020wiener are unread. The two author statements of the gap (Pan, Seemann) are its strongest support. | **K2** (consequence); **K8** |
| G3 | An audit of turning results against the **study's own** label repeatability | [tavares2026integration]<!--ref:tavares2026integration--><!--anchor:section:abstract--> (evaluation-audit review, abstract only); [ting2026crosstool]<!--ref:ting2026crosstool--><!--anchor:quote:would%20likely%20be%20larger%20against%20raw%20per-pass%20readings--> (milling label audit) | A count of turning RMSE and MAE results below the floor, coded by split type and by how labels were processed | **Weak.** The Tavares full text and pimenov2022critical are unread. Only open-access full texts are feasible. | **K1** |
| G4 | Label quality as a **manipulated factor** (thinning, interpolation, injected measured noise), separating training effects from scoring effects, on real data | [ting2026crosstool]<!--ref:ting2026crosstool--><!--anchor:none:--> (observational); [zhang2026randomsplit]<!--ref:zhang2026randomsplit--><!--anchor:section:record-description--> (permutation control); [ahangar2026trustworthy]<!--ref:ahangar2026trustworthy--><!--anchor:section:6.21--> (label density); repo M06 `label-thinning-gain` (internal simulation, A/B framing) | A controlled manipulation on real turning histories, with held-out error, ranking and coverage | **Weak.** Lit-A was rate-limited, and sun2020wiener is unread. M06 overlaps internally but is not a publication. | K2, K6, K1 (as a control) |
| G5 | Interval coverage when a **whole Vc level** is held out in turning, both per inspection and simultaneously per insert | [pusmajurado2026fewshot]<!--ref:pusmajurado2026fewshot--><!--anchor:none:-->; [karandikar2014bayes]<!--ref:karandikar2014bayes--><!--anchor:section:Table-2-->; milling [smakova2026protocol]<!--ref:smakova2026protocol--><!--anchor:none:--> (no coverage under LOCO) | Coverage under a whole-level holdout, including covariate-shift-weighted variants | **Weak.** Unread: gultekin2026trustworthy, the bernini2024hybrid full text, shen2020multicondition, kim2026uda and liu2026crosscondition. Tavares's OOD subset (R7) has not been checked. | K5, K4 |
| G6 | Posterior-predictive **VB(t)** from a wear-rate law at a truly new speed, with coverage and independent inserts | [karandikar2014bayes]<!--ref:karandikar2014bayes--><!--anchor:section:Table-2--> (endpoint only); [laakso2019logit]<!--ref:laakso2019logit--><!--anchor:section:abstract--> (process UNKNOWN); drilling [ponce2026drilling]<!--ref:ponce2026drilling--><!--anchor:section:abstract--> | A VB trajectory, a true speed holdout, and coverage | **Weak.** OpenAlex ran out after lit-C Q21, and the cited-by chase on Karandikar 2013 failed. wei2026mechanism and lu2026wearrate are unread. | K4, K5 |
| G7 | Validation of Taylor or Colding extrapolation to a held-out speed across many studies | [karandikar2014bayes]<!--ref:karandikar2014bayes--><!--anchor:section:Table-2--> | Any reanalysis across several studies | **Weak.** Not searched directly; the log admits this. | K4 |
| G8 | **Calibrated** intervals between inspections, as a function of inspection cadence (sparse optical inspections plus a sensor state-space model) | [nouioua2026observer]<!--ref:nouioua2026observer--><!--anchor:section:record-description-->; [parkulsoy1993theory]<!--ref:parkulsoy1993theory--><!--anchor:section:abstract-->; [leonardi2026kalman]<!--ref:leonardi2026kalman--><!--anchor:section:record-description--> | Only the coverage reporting. The architecture already exists. | **Weak and likely closing.** The Nouioua manuscript is unread, and the record already varies four cadences. | K6 |
| G9 | A matched-exposure **AB-versus-BA** speed-reversal test of additivity for VB, with replicated inserts and a common terminal inspection | [memarianpour2021initial]<!--ref:memarianpour2021initial--><!--anchor:section:Table-3-->; repo-screened Abeni 2025, Jemielniak 1985, Pálmai 2014, Albertelli 2022 | Equal time per speed, a formal additivity test, and replication | **Weak.** OpenAlex was exhausted. The Albertelli full text returned 503 and Abeni's repository returned 403. | K10 (threat I1), K4, K9 |
| G10 | The measured incremental VB value **and cost** of a common-reference-speed observation at held-out production speeds, with stops equalised | [yoshino2010twospeed]<!--ref:yoshino2010twospeed--><!--anchor:section:claim-1-->; [nagasue2019testworkpiece]<!--ref:nagasue2019testworkpiece--><!--anchor:none:-->; [avantec2020testmachining]<!--ref:avantec2020testmachining--><!--anchor:none:-->; Werthwein WO2023036828A1; Moriwaki 2004 | Validation numbers for AB against AA, BB, exposure and first-part comparators under an equal observation budget | **Weak.** Google Patents returned 503 after 5 queries. Fanuc and Avantec are snippet-level. Elsevier abstracts were withheld. | K10 |
| G11 | An open turning dataset with ≥3 inserts per condition, ≥2 speeds, full lives with measured VB, and a dynamometer plus cheap sensors | ExtraDrey (lit-D T1); Vicomtech (T2, [debarrena2023brnn]<!--ref:debarrena2023brnn--><!--anchor:none:-->) | Replicated speeds, flagged measured VB, and raw synchronised signals | **Moderate.** The Zenodo, DataCite and Kaggle searches completed. Not covered: IEEE DataPort files, supplementary files and on-request data. bahador2025mems and barbosa2026microcontroller are unread. | Blocks K5 and K9. A by-product of K10 or K7. |
| G12 | How much wear information a cheap sensor retains relative to a dynamometer under a speed shift, **tied to wear**, in turning | [kuntoglu2020sensorial]<!--ref:kuntoglu2020sensorial--><!--anchor:section:abstract-->; [kossakowska2021suitability]<!--ref:kossakowska2021suitability--><!--anchor:quote:no%20SF%20is%20always%20related%20to%20the%20tool%20wear-->; [denkena2020feeling]<!--ref:denkena2020feeling--><!--anchor:section:abstract-->; milling [schueller2022generalizability]<!--ref:schueller2022generalizability--><!--anchor:section:abstract--> | A wear-tied comparison under a held-out speed, with replication at insert level | **Weak.** bahador2025mems, barbosa2026microcontroller and herreragranados2024multisensor are metadata-only, and Semantic Scholar returned 429. | K7 |
| G13 | A change of wear mechanism (built-up edge, crater, notch) as the moderator of cross-speed transfer failure | [memarianpour2020initial]<!--ref:memarianpour2020initial--><!--anchor:section:abstract-->; Jemielniak 1985 (repo-screened); threat C3 | Per-tool mechanism labels linked to transfer error | **Weak.** Not searched directly, and the data do not exist. | K9 |
| G14 | Control of the perturbation from inspection stops inside an added-cut design | [pereira2009interruptions]<!--ref:pereira2009interruptions--><!--anchor:section:Table-4.15-->; [fili2009pruefschnitt]<!--ref:fili2009pruefschnitt--><!--anchor:quote:almost%20cycle-time%20neutral--> | Any active-sensing study that equalises stops and reports VB before and after the paired cut | **Weak.** It rests on a single MSc thesis, and the patent search was incomplete. | K10, K6, K2 (label history) |
| G15 | A replicated turning design that separates condition effects from edge effects in evaluation | [schwarz2026wavelet]<!--ref:schwarz2026wavelet--><!--anchor:section:abstract-->; [pusmajurado2026fewshot]<!--ref:pusmajurado2026fewshot--><!--anchor:none:--> | Two or more inserts per condition, so that LOTO, LOCO and leave-one-insert-out can be estimated separately | **Weak.** The Schwarz full text returned 503, and the snippet about partner edges is unverified. | K3 (as a control), K5 |

**No longer gaps (closed by records read at FT or Abs level):**

| ID | Former gap | Closed by | Consequence |
|---|---|---|---|
| X1 | Comparing split designs as a contribution in its own right | [smakova2026protocol]<!--ref:smakova2026protocol--><!--anchor:none:--> (FT; turning Ra/HV and milling VB); [zhang2026randomsplit]<!--ref:zhang2026randomsplit--><!--anchor:section:record-description--> | **K3 rejected** as a headline; keep it as a control |
| X2 | "Imperfect labels matter" as a general point | [ting2026crosstool]<!--ref:ting2026crosstool--><!--anchor:quote:would%20likely%20be%20larger%20against%20raw%20per-pass%20readings-->; [vonhahn2022bestpractices]<!--ref:vonhahn2022bestpractices--><!--anchor:none:--> | K1 and K2 must be turning-specific and quantitative |
| X3 | Sparse optical inspections fused with an observer, as an architecture | [parkulsoy1993theory]<!--ref:parkulsoy1993theory--><!--anchor:section:abstract-->, [parkulsoy1993experiment]<!--ref:parkulsoy1993experiment--><!--anchor:section:abstract--> | K6 can only be about calibration |
| X4 | Bayesian Taylor tool life in turning | [karandikar2014bayes]<!--ref:karandikar2014bayes--><!--anchor:section:Table-2--> | K4 must not be phrased as "Bayesian tool life" |
| X5 | Paired dynamometer and cheap-sensor turning data | [mitrovic2025sound]<!--ref:mitrovic2025sound--><!--anchor:none:-->; [denkena2026timeseries]<!--ref:denkena2026timeseries--><!--anchor:none:--> | K7 is novel only if it is tied to wear and to a speed holdout |

---

## 5. Unread high-risk records that could close each gap, ranked by threat to novelty

Each rank combines two things: how likely the record is to pre-empt a surviving claim, and how central that claim is to the candidates recommended in §7. "How to obtain" repeats the legal routes already named in the lit files.

| Rank | Record (citekey or ID) | Process | Current access | Could close | Threatens | Why this rank | How to obtain (legal) |
|---|---|---|---|---|---|---|---|
| 1 | **Nouioua cluster:** the manuscript or README behind [nouioua2026observer]<!--ref:nouioua2026observer--><!--anchor:section:record-description--> (concept 10.5281/zenodo.24281659; v2 10.5281/zenodo.25063203), and [nouioua2026telecentric]<!--ref:nouioua2026telecentric--><!--anchor:section:record-description--> (10.21227/qrtk-hj33) with its TIM manuscript TIM-26-02081 | turning | Desc only | G8 (the architecture almost certainly; coverage UNKNOWN); G1 and G2 (possible); G4 | **K6** (very high); **K2** (moderate to high) | One group appears to hold both the inspection-cadence observer **and** a telecentric turning VB dataset with "repeated captures under varied illumination". The dataset is tied to an instrumentation-journal manuscript, which is plausibly where a repeatability analysis would appear. The log's iteration 0 also lists a "Nouioua 2026 (damping and frequency across edges)" record as known prior art; whether it is the same group is UNKNOWN. | Approve the Zenodo README or zip download; contact the authors |
| 2 | gultekin2026trustworthy (10.1007/s11665-026-15718-6) | UNKNOWN | Meta (an unverified snippet mentions duplicates, regression-generated wear values and global 90% coverage) | G3, G2, G5 | **K1**, **K5**, K2 | The title combines label integrity with calibrated UQ for flank wear. If it is a turning study, it hits K1 and K5 directly. | Springer retry or library access |
| 3 | García-Pérez 2023, J. Manuf. Syst. 68:85–98 (10.1016/j.jmsy.2023.03.005; no campaign citekey) | turning (in situ) | Meta (the "MAE < 5 µm" snippet is unverified) | G1, G3 | **K2**, K1 | Lit-E calls it the most important unread record. In-situ turning imaging is where repeatability against a reference would be reported. Its 50 citing works were screened by title with no match, which lowers the risk from its descendants but not from the paper itself. | Library access (Elsevier returned 403) |
| 4 | [tavares2026integration]<!--ref:tavares2026integration--><!--anchor:section:abstract--> full text (10.1016/j.jmapro.2026.07.068), plus liu2026crosscondition (10.1016/j.ymssp.2026.115385) | review (turning and milling) | Abs / Meta | G3; G5 and G6 (by listing OOD studies) | **K1**, **K4**, **K5** | Its reporting-maturity audit may already code "error versus label repeatability" (K1). Its OOD subset of about 38 studies, and Liu's systematic cross-condition review, are where a turning held-out-speed study would be catalogued (R7). | Library access |
| 5 | [bernini2024hybrid]<!--ref:bernini2024hybrid--><!--anchor:section:abstract--> full text (10.1016/j.ymssp.2024.111163; CC-BY) | UNKNOWN (likely turning) | Abs; copies bot-blocked | G5, G6, G8 | K4, K5, K6 | Probabilistic RUL from direct VB at untested conditions. If it is turning and reports coverage, it closes parts of three gaps. | A team member downloads the CC-BY copy manually |
| 6 | sun2020wiener (10.1007/s00170-020-05264-3) | UNKNOWN | Meta | G2, G4 | K8, and the simulation half of K2 | It builds wear-measurement variability into an RUL degradation model, which is the decision-consequence space. | Library access |
| 7 | **Patent cluster:** full texts of [nagasue2019testworkpiece]<!--ref:nagasue2019testworkpiece--><!--anchor:none:--> (US10705000B2) and [avantec2020testmachining]<!--ref:avantec2020testmachining--><!--anchor:none:--> (DE102020203375A1); the Okuma family of [yoshino2010twospeed]<!--ref:yoshino2010twospeed--><!--anchor:section:claim-1--> (JP5543890B2); WO2016189911A1, JP7255427B2 and CN104741638B; Espacenet CPC B23Q17/09 and G05B19/4065 | mixed | Snip / Meta | G10, G14 | **K10** | The mechanism is already conceded. Patents seldom report validation numbers, so the risk to the narrowed benchmark claim is moderate. Ranked here because K10 is not recommended as the headline. | Espacenet, once patent access returns |
| 8 | shen2020multicondition (10.1007/s10845-020-01625-7); kim2026uda (10.1016/j.aei.2025.103883) | UNKNOWN | Meta | G5 | K5 | Held-out-condition designs (a snippet mentions holding out one condition; the other targets "novel operating conditions"). Probably point predictions, but UNKNOWN. | Library access |
| 9 | wei2026mechanism (10.1016/j.jmapro.2026.07.007); lu2026wearrate (10.1016/j.wear.2026.207263) | UNKNOWN | Meta | G6, G7 | K4 | Wear-rate laws that depend on condition. A direct competitor if either holds out a speed. | Library access |
| 10 | bahador2025mems (10.1007/s00170-025-15870-8); barbosa2026microcontroller (10.1109/access.2026.3718875); herreragranados2024multisensor (10.1007/s00170-024-13959-0); lin2026spindletorque (10.18494/sam6832) | turning and milling / UNKNOWN | Meta | G12, G11 | K7 | Their titles match the low-cost viability question, and they may link data. | Springer retry; IEEE Access is open access |
| 11 | de Barrena 2023 §3 ([debarrena2023brnn]<!--ref:debarrena2023brnn--><!--anchor:none:-->) | turning | repo card | G11 (in the reverse direction) | K5 on public data | It could **reopen** K5 on public data if it documents the conditions behind the Vicomtech clusters. That threatens the rejection, not the novelty. | Existing repo access |
| 12 | [marciniak2026hobbing]<!--ref:marciniak2026hobbing--><!--anchor:section:abstract--> full text | gear hobbing | Abs (the inter-annotator IoU of 0.814 is snippet-only) | G1 (across processes) | K2 (low) | A possible multi-annotator precedent outside turning | Springer retry |
| 13 | pimenov2022critical, pang2026bayesian, nguyen2026physicsgp, patel2025reliablelabels, redjaimia2026labelconstruction, sun2024pseudolabels (Crossref and Semantic Scholar disagree on its title) | mixed / UNKNOWN | Meta | G3, G5, G4 | K1, K5 | Lower prior: reviews and UQ comparators, mostly milling where the process is known | Library access |
| 14 | Albertelli 2022 full text; Abeni 2025 repository copy (both repo-screened) | turning | Abs (repo) | G9 | K10, K4 | Would settle whether Albertelli's "generalised model" is a Miner-type integral | Springer OA retry; Abeni repository |
| 15 | The parent paper of Türker's Mendeley record (10.17632/yrs5ktv78w.1) | milling | Desc | G5 (as a method precedent) | K5 (low for turning) | Label-free reliability signals under unseen conditions, in milling | Search again once rate limits clear |
| 16 | karandikar2012spindle (10.1016/j.jmsy.2012.07.013) | UNKNOWN | Meta + Snip | Choosing speed B (lit-B open item 3) | K10 (secondary) | Uses value of information to choose test speeds | Library access |

---

## 6. Evidence convergence map

**Strong.**
```
[==========] Split design and calibration unit change error, ranking and coverage (MILLING)
             smakova2026protocol, zhang2026randomsplit, ting2026crosstool, huynh2026conformal, + 3 deposits; FT to Desc
[========= ] The sparse-inspection + state-space architecture already exists (TURNING)
             parkulsoy1993theory/experiment, niaki2016ekf, sadhukhan2021ukf, leonardi2026kalman, nouioua2026observer; Abs to Desc
```

**Moderate.**
```
[=======   ] Mechanism prior art for diagnostic or reference cuts (mixed process)
             yoshino2010twospeed, nagasue2019testworkpiece, avantec2020testmachining, Werthwein, Moriwaki; FT (machine translation) to Snip
[======    ] Turning VB label spread, one component at a time
             daicu2022methodology, xiang2026optical, sassi2022invision, sun2018onmachine; FT and repo cards
[======    ] No open turning dataset with replicated speeds (lit-D inventory of 22 turning sets)
```

**Emerging.**
```
[====      ] Under-coverage when the unit shifts (TURNING leg)
             karandikar2014bayes and karandikar2013rul, by inference; countered by pusmajurado2026fewshot
[===       ] An inspection or a short speed excursion perturbs the wear trajectory (TURNING)
             pereira2009interruptions; memarianpour2021initial
[===       ] Label quality changes model scores (MILLING segmentation only)
             bilal2024annotation
```

**Mixed.**
```
[===       ] Additivity under speed change (TURNING)
             Abeni and Albertelli versus Jemielniak, Pálmai and memarianpour2021initial
```

**Gaps (0 sources found).**
```
[          ] Structured label error changes turning rankings or decisions
[          ] Coverage under a whole-speed holdout in turning (R7 still open)
[          ] A matched AB/BA additivity test for VB
[          ] The measured value and cost of a reference-speed observation
```

---

## 7. INDEPENDENT JUDGEMENT (synthesis agent; for team review, not a decision)

### 7.1 The candidates the evidence best supports

**1. K2 with K8 folded in: measured structured VB label error in turning, and whether it changes rankings and replacement decisions.** This is the best-supported candidate. Its novelty is "moderate, defensible" at best, and that has not yet been shown.

**Why it is supported.**
- **It targets the binding threat.** K2 addresses construct threat C2, which every downstream turning study inherits, the repo's own K10 included.
- **The closest authors state the gap themselves.** [pan2026masklennet]<!--ref:pan2026masklennet--><!--anchor:section:2.1.3--> (milling) and [seemann2026challenges]<!--ref:seemann2026challenges--><!--anchor:quote:no%20calibrated%20flank%20wear%20width%20values%20were%20available--> (turning) are the only on-target author statements of a gap anywhere in the campaign.
- **Only isolated pieces exist.** Turning studies cover one variance component at a time (G1). Lit-E's cited-by chases found nothing that combines them.
- **It is the most feasible candidate (Q3).** Retired inserts cover the remount and repeat components. Public turning images (T4, T5, possibly ExtraDrey) cover the reader and illumination components with no lathe time (§2, Theme 5).
- **A negative result is still useful (Q2).** It would bound the margin that any turning study on comparable optics can claim.

**What it must show to be more than routine metrology.** Independent noise is textbook errors-in-variables (lit-E §3). The paper must show that **measured structure** changes a conclusion that independent noise would not. Examples:
- a reader-specific bias that reorders model rankings;
- wear-stage heteroscedasticity that erases a claimed improvement in the steady stage;
- deposits that shift decisions at VB = 0.3 mm.

If the measured structure turns out weak, the paper reduces to an MSA with a negative consequence. That is publishable, but it is not a strong novelty.

**Specific risks.**
1. **The heteroscedasticity hypothesis rests on one series with 2 degrees of freedom** (R2). Treat it as a prediction to test, not a premise.
2. **Too few readers.** With 3 readers, the reader variance component also has only 2 degrees of freedom, which is the same weakness criticised in Xiang. Plan at least 5–6 readers, or report that component as exploratory.
3. **The denominator decides the %GRR verdict** (rival R3 in the prediction matrix). SYNTHESIS ARITHMETIC, using an assumed σ_GRR of 5–10 µm (an illustrative range taken from §2, Theme 2, not a measurement):

   | Convention | Calculation | %GRR |
   |---|---|---|
   | 6σ against a 300 µm criterion (the criterion used in [nouioua2026telecentric]<!--ref:nouioua2026telecentric--><!--anchor:section:record-description-->; the ISO 3685 value was not re-verified in this campaign) | 6 × (5 to 10) / 300 | 10–20% |
   | σ against an assumed uniform wear spread of 0–300 µm (SD ≈ 87 µm) | (5 to 10) / 87 | 6–11% |

   The 10% falsifier therefore sits right on the boundary. Preregister the denominator.
4. **Selection bias in retired workshop inserts.** Their process history is unknown, some may not be turning inserts, and end-of-life wear is probably over-represented relative to early and steady wear. That biases the stage stratification. Record provenance and verify that each insert is a turning insert.
5. **The ranking consequence will probably be a simulation with measured inputs.** Public turning sets with images do not link to usable sensor histories: ExtraDrey has the M13 alignment problem, and Nouioua has only 3 edges. Say so plainly.
6. **K8 may come out small (a hypothesis to preregister as two-sided).** The time-equivalent error of a threshold decision is about σ_L / (dVB/dt). In accelerated wear dVB/dt is large, so the loss in replacement timing may be small even if σ_L grows with wear. Label noise may matter most for **rankings in the steady stage**, not for replacement.

**Kill checks before any novelty claim** (in the §5 order): the Nouioua TIM manuscript and dataset documentation; García-Pérez 2023; Gültekin 2026; sun2020wiener; and Marciniak 2026 as a cross-process precedent. Q1 also requires a patent search, and none has been run for K2.

**2. K1, an audit of reported turning errors against the label floor: a conditional companion to K2, not a standalone paper.**

**Why it is supported.**
- The errors-in-variables bound gives a crisp, falsifiable diagnostic (Theme 2, point c).
- The milling precedent [ting2026crosstool]<!--ref:ting2026crosstool--><!--anchor:quote:would%20likely%20be%20larger%20against%20raw%20per-pass%20readings--> shows the signature can be detected: a residual far below optical repeatability.
- A concrete turning instance exists in the repo itself: Vicomtech labels are interpolated without measured-point flags.
- The unit of analysis is cheap.

**Why it is weaker than K2.**
- **Construct validity.** Most turning studies do not report their own repeatability (Seemann, Pan), so the floor must be imputed from the instrument class (rival R1). Most results may end up coded UNKNOWN.
- **Access bias.** The campaign hit Springer 503 and Elsevier 403 repeatedly, so a K1 sample built on open access would be weighted towards MDPI journals.
- **Possible pre-emption.** [tavares2026integration]<!--ref:tavares2026integration--><!--anchor:section:abstract--> (full text unread) and Gültekin may already cover this axis.
- **Likely main result.** "Most turning studies cannot be assessed" is a reporting-audit finding close to Tavares's, so its novelty is lower.

**Use.** As the literature-consequence section of a K2 paper ("X of Y extractable turning results report error below the measured floor of a comparable instrument"), not as a separate contribution.

**3. K4, Taylor or Colding extrapolation to a held-out speed re-analysed from published curves: a conditional desk alternative that needs its construct fixed.**

**Why it is supported.**
- Practitioners do extrapolate tool-life laws (Q2).
- The Karandikar inference (Theme 4) hints at under-coverage in the one turning stream that reports intervals.
- G6 and G7 remain open in the searched corpus.

**Why it is only conditional.**
1. **Its novelty was not searched directly** (G7, weak).
2. **The result is foreseeable.** Most published turning wear curves have one insert per speed. A two-speed fit on such data cannot include between-insert scatter, so its intervals will under-cover by construction, and that result is predictable without the study. K4 is informative only if it is restricted to studies with replicated inserts per speed, or if it uses an external prior for between-insert variance with a sensitivity analysis.
3. **"Within its stated interval" rarely applies.** Few papers state intervals, so the study would test our interval method, not the literature's.
4. **Threats:** the Tavares OOD subset, liu2026crosscondition, wei2026mechanism and lu2026wearrate.

**Use.** First run a direct search for multi-study validation of Taylor or Colding extrapolation. Proceed only if that comes back empty **and** at least about 10 published turning studies with replicated inserts at 3 or more speeds can be found. The figure of 10 is a judgement, not a power calculation.

### 7.2 The other candidates

| Candidate | Status | Main reason (evidence) |
|---|---|---|
| K3: split inflation on public turning data | **Rejected** as a headline; keep as a control | Closed by X1 ([smakova2026protocol]<!--ref:smakova2026protocol--><!--anchor:none:--> FT, plus three milling deposits). On turning VB it would be an incremental replication. |
| K5: conformal coverage under a speed shift | **Rejected on public data; blocked in the lab** | No public turning set has replicated speed cells (G11, lit-D). In the lab, 3 test inserts per held-out speed cannot establish coverage (S1), and Gültekin may pre-empt it. The prediction that weighted conformal fails (Theme 1) is the most interesting version, but it needs about 6 or more inserts per held-out speed, which exceeds the stated 9–12 inserts over 3 speeds. |
| K6: identifiability under sparse inspection | **Blocked; high pre-emption risk** | The architecture is closed (X3), and [nouioua2026observer]<!--ref:nouioua2026observer--><!--anchor:section:record-description--> already varies four cadences. It overlaps repo M06. Real cadence experiments also perturb wear ([pereira2009interruptions]<!--ref:pereira2009interruptions--><!--anchor:section:Table-4.15-->). Reassess only after reading Nouioua. |
| K7: retention of low-cost sensor information under a speed shift | **Weakened** | Paired data already exist (X5). It needs a lathe, a dynamometer and replicated inserts (Theme 6), and four related papers are unread (§5, rank 10). At most a secondary analysis of a lab study. |
| K8: an inspection policy driven by label noise | **Folded into K2**; not standalone | It depends on K2's measured inputs. Decision-cost precedents exist in milling ([raszka2026conformal]<!--ref:raszka2026conformal--><!--anchor:section:record-description-->, [huynh2026conformal]<!--ref:huynh2026conformal--><!--anchor:none:-->). The consequence may be small (§7.1, risk 6). |
| K9: mechanism change as the hidden cause of transfer failure | **Blocked** | Public turning data have no per-tool mechanism labels (lit-D), and the question was not searched directly (G13). |
| K10: the paired A/B reference cut as a measurement-first pilot | **Weakened; conditional lab follow-up only** | Combination novelty is weak, given the mechanism prior art (Theme 3). Lathe access is unconfirmed (F1). There are 3 test inserts per held-out speed (S1). The simulated gain of about 1 µm is below every repeatability component (C2). Cut B may perturb the A trajectory (Pereira, Memarianpour; G9 and G14). Its value is as a data source for G11 and G9, not as a headline. |

**Outside K1–K10 (INDEPENDENT JUDGEMENT, flagged for the team).** If lathe access is confirmed, the corpus supports a cleaner lab question than K10's predictive gain: **is VB a sufficient state in turning?**
- **Design.** Bring inserts to a common VB checkpoint through different speed histories, with equal exposure and in AB-versus-BA order. Then compare the subsequent wear rate under one common condition.
- **Why it matters.** It closes G9, and it tests the assumption shared by K10, K6 and every VB-state observer (§2.7).
- **Prospects.** The effect could be large: Memarianpour's increments differ about tenfold. Its novelty is still only weakly evidenced (G9).

### 7.3 Where the campaign log over-reads thin evidence

1. **The Pereira direction is inverted (R6).** The log says fewer stops raised tool life. The source, as recorded in lit-B, shows the opposite. The qualitative point that stops perturb wear survives. But it rests on one MSc thesis, one condition, small replicates, a partly garbled table and an untested cooling explanation, and the log applies it to K2 and K6 without these caveats.
2. **"Confirms threat C2" (R16).** The floors come from other instruments; in Xiang's case, an in-situ chromatic-confocal sensor. The repo's microscope is unmeasured. A paired MAE difference on shared labels responds to noise through attenuation and variance, not by simple addition. "Raises the prior" is the wording the evidence supports.
3. **"Remount SD grows with cutting length" became the core of K2.** The series (4.8, 6.1, 1.7, 2.2, 12.5, 12.0 µm) is not monotone. Each point has 2 degrees of freedom, and the 95% intervals overlap (R2). It comes from one tool, and the abstract and body disagree. Yet the log builds K2's central structure ("stage-dependent (heteroscedastic)") on it.
4. **Processes are mixed in the magnitude check.** The log compares turning label floors with **milling** model errors (10.2 µm in Pan, 30.9 µm in Ahangar). The only turning model error in µm anywhere in the campaign is [zhang2018robust]<!--ref:zhang2018robust--><!--anchor:section:abstract--> at an RMSE of 7.80 µm, which is abstract-level and cross-material. So "same order as reported model errors" is not yet shown for turning (AGENTS.md rule 6).
5. **Sassi is counted as a repeatability "piece".** [sassi2022invision]<!--ref:sassi2022invision--><!--anchor:section:4--> reports a range of agreement between instruments, not repeatability (lit-E §4).
6. **Absence is used asymmetrically.** "Keeps K4 and K5 alive" rests on rate-limited searches, while [tavares2026integration]<!--ref:tavares2026integration--><!--anchor:section:abstract--> reports about 38 studies with OOD testing. The log cites Tavares only against K1 (R7).
7. **"First empirical benchmark" for K10 is a priority claim.** Academic recall was limited too (Elsevier abstracts withheld; Semantic Scholar 429), not only patent recall. The benchmark gap (G10) is weak.
8. **Okuma is reported without its caveats.** The log omits that the main embodiment is a machining centre and that the reading was a summary of a machine translation, with the claim text not verified verbatim (R8). That is harmless for a conservative novelty stance, but it must not become "turning evidence".
9. **Zenodo descriptions are treated as content.** The Nouioua risk is correctly flagged. But its specifics ("four inspection intervals", "Kalman comparator") are known only from a description whose creator lists disagree between indexes, and whose manuscript was not located.
10. **Stop criterion Q1 has not been met for any candidate, and the log does not say so.** Q1 requires a patent search, yet only angle B ran one (5 queries before HTTP 503). No patent search exists for K1, K2 or K4. Cited-by chases from the closest work exist for K2 (Daicu, García-Pérez) and K4 (Karandikar 2014, Part 2). For Karandikar 2013 the chase failed, and for Tavares (K1) none was run.
11. **One feasibility premise is unverified.** The candidates-v1 triage ("K2, then K1 … strongest on S1, C2 and F1") still holds. But K2's feasibility assumes retired workshop inserts that the log has not verified as turning inserts with known provenance (§7.1, risk 4).

### 7.4 Stop-criteria status (Q1–Q6) for the three supported candidates

| | Q1 Novelty | Q2 Significance | Q3 Feasibility | Q4 Rigor | Q5 Verified evidence | Q6 Independent review |
|---|---|---|---|---|---|---|
| K2 (+K8) | **Not met.** No patent search; 5 unread kill-check records | Likely met. It bounds every turning margin, and a negative result is informative. | Likely met (retired inserts and public images). Insert provenance unverified. | Not started. Needs a power or precision plan for the variance components (5–6 or more readers) and a preregistered %GRR denominator. | Partial. The key turning magnitudes come from repo cards and FT reads that still need ledger rows. | Not done |
| K1 | **Not met.** Tavares and Gültekin unread; no patent search | Moderate | Uncertain (full-text access) | Not started. Needs a floor-imputation rule and two-rater kappa. | Partial | Not done |
| K4 | **Not met.** Not searched directly | Moderate | Uncertain (needs replicated published curves) | Not started | Partial (Karandikar FT) | Not done |

### 7.5 Recommendation to the caller (not executed; downstream of Phase 3)

1. Run the read-to-kill sequence in the §5 order, ranks 1–4 first. Every route is a legal one already named in the lit files.
2. Decide whether to correct the Pereira line in `RESEARCH-LOG.md` (R6) and the "confirms C2" wording (R16). I did not edit the log.
3. Pass the register issues in Appendix A to the integrator before any `SOURCES.md` or `refs/library.bib` merge.
4. If the kill checks leave G1 and G2 open, move K2 to `$gap-to-novelty` and `$experiment-design`, carrying the preregistration points listed in §7.1.

---

## 8. Synthesis limitations

- **No primary source was read in this step.** Every finding depends on the lit agents' reading and on the access level they recorded. Many findings are only at abstract or description level.
- **All five angles were rate-limited or blocked.** OpenAlex and Semantic Scholar hit rate limits, and publishers blocked access (Springer 503, Elsevier 403, Polimi 403). Every "not found" is bounded by these limits.
- **Repo-screened records were not re-read.** Daicu, Xiang 2026, Holst, Pusma Jurado, Abeni and the others enter only through the summaries quoted in the campaign files. Their cards were not re-read here.
- **The arithmetic is mine and labelled as such.** It covers:
  - the Pereira percentages;
  - the chi-square intervals on the Xiang SDs, which assume normal readings and the 2 degrees of freedom reported by lit-E;
  - the illustrative %GRR ratios, which use assumed σ values, not measurements;
  - the Tavares count (0.311 × 122).

  None of these is a source finding.
- **Non-English coverage was thin.** Lit-B ran three web queries (German, Japanese, Chinese). Lit-E searched no non-English literature.
- **The cross-paper tension inventory is a scoped scan, not complete pairwise detection** (Coverage note, §3).
- **The citation markers depart from the ARS rule in two ways** (Appendix A). Records without a campaign citekey carry no `ref` marker. Many anchors are `none`, because the campaign context holds no locator.
- **This is a narrative and integrative synthesis.** It makes no systematic-review or PRISMA claim, consistent with the review form stated for the campaign.

---

## Appendix A. Records cited without a campaign citekey, and register issues for the integrator

**A1. Records named only by author and year, patent number or dataset ID (no `ref` marker emitted).**

| Record | Identifier in the campaign files | Where it appears | Used in |
|---|---|---|---|
| Abeni 2025 (Procedia; Wear) | repo claims C122 and C138 | lit-C §3(c); RESEARCH-LOG | R3, G9 |
| Jemielniak 1985 | repo claim C146 | lit-C §3(c) | R3, G9, G13 |
| Pálmai 2014 | — | lit-C §3(c) | R3 |
| Albertelli 2022 | — | lit-C §3(c) | R3; §5 rank 14 |
| Stemmer 2025 | — | lit-C §3(a) | Theme 4 |
| Moriwaki 2004 | 10.1299/jsmec.47.933 | lit-B §1, §3 | Theme 3; G10 |
| Kisel 2025 | 10.17212/1994-6309-2025-27.4-194-205 | lit-B §1 | Theme 3 |
| Koren 1991 | 10.1115/1.2896379 | lit-B §1 | Theme 3 |
| Kaye 1993 thesis and Kaye 1995 | 1995: 10.1016/0890-6955(94)E0031-D | lit-B §1, §3 | Theme 3 |
| Lim 2026 (milling) | — | lit-B; RESEARCH-LOG | Theme 3 |
| Werthwein | WO2023036828A1 | lit-B §3; RESEARCH-LOG | Theme 3; G10 |
| García-Pérez 2023 | 10.1016/j.jmsy.2023.03.005 | lit-E §2 (metadata) | §5 rank 3 |
| ExtraDrey v1.0 | lit-D T1; 10.15480/882.17237 | lit-D §2a | Themes 2 and 5; G11 |
| Vicomtech dataset | lit-D T2; GitHub @fa79411 | lit-D §2a | Themes 2 and 5 (paper card: debarrena2023brnn) |
| Brili & Ghavi microscopic images | lit-D T4; 10.5281/zenodo.19239342 | lit-D §2a | Themes 2 and 5 |
| CETIM XQuality | lit-D T10; Kaggle cetimai/xquality-cnc-turning-data | lit-D §2a | Theme 5 |
| Türker Mendeley record | 10.17632/yrs5ktv78w.1 | lit-D §2b note | §5 rank 15 |

**A2. Register inconsistencies found while synthesising.** These are for the integrator; I corrected none of them here.

1. **Park & Ulsoy 1993 has two citekey schemes.** Lit-B uses `park1993observer` for both DOIs (10.1115/1.2901635 and 10.1115/1.2901636). Lit-C uses `parkulsoy1993theory` and `parkulsoy1993experiment`. Choose one before merging into `refs/library.bib`.
2. **Ahangar 2026 has two citekeys** for the preprint and the published version: `ahangar2026bias` (10.20944/preprints202608.0160.v1; lit-A; process tagged UNKNOWN) and `ahangar2026trustworthy` (10.3390/ai7100400; lit-E; process tagged milling). Settle the process as milling (R9) and decide whether to keep both keys.
3. **The Sahu dataset DOI differs between files.** Lit-B gives 10.5281/zenodo.24282255 and lit-D gives 10.5281/zenodo.24282256, probably a concept DOI against a version DOI. Verify on DataCite. The README provenance caution applies (R11).
4. **`kumarg2026review` has an unusual DOI form** (10.3390/machines0004740728). Lit-C says it resolves on Crossref. Re-check it before citing.
5. **`sun2024pseudolabels`:** Semantic Scholar lists this DOI under a different title (lit-A). Crossref was used.
6. **Karandikar 2014** gives MS309 steel in its abstract but forged AISI 4137 in §4.1. The 2013 and 2014 papers probably come from one campaign (R10). Do not count them as independent replications.
7. **Nouioua records:** the creator lists differ between OpenAlex and the Zenodo v2 API (lit-C). Whether this group is the one behind the "Nouioua 2026 (damping and frequency across edges)" record in the repo's prior-art list is UNKNOWN.
8. **Xiang 2026:** the abstract and body disagree on the lower SD endpoint (2.2 against 1.7 µm, lit-E).
9. **RESEARCH-LOG wording to correct (the caller's decision):** the Pereira direction (R6), "confirms threat C2" (R16), and the Smakova LOCO and conformal phrasing (R13).
