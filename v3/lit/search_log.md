# Reproducible Literature Search Log

**Search date:** 2026-12-27  
**Analyst:** `lit-reviewer` (Wave 1 Track 4 — Independent Literature Investigation & Novelty Challenge)

---

## 1. Databases & Access Audit (Strict Legal Access Policy)

| Source / API | Accessed? | Purpose | Notes / Limitations |
|---|---|---|---|
| **OpenAlex REST API** (`api.openalex.org/works`) | **YES** | Reproducible keyword queries, OA locations, licenses, exact inverted-index abstracts | Free legal API; polite User-Agent used |
| **Crossref REST API** (`api.crossref.org/works/{doi}`) | **YES** | Canonical DOI metadata verification (authors, journal, vol/issue/pages, dates, license) | Rate-limited briefly (HTTP 429 on first rapid loop); retried politely |
| **Europe PMC REST API** (`ebi.ac.uk/europepmc/webservices/rest`) | **YES** | PMCID lookup & full-text XML (`PMC5706177`, `PMC6519266`, `PMC6710621`, `PMC11019967`) | Legal OA XML only |
| **Web search (`search_web`)** | **YES** | ISO catalogue refs, clause previews, prior-art discovery, adversarial novelty checks | No date limit |
| **Institutional / Publisher OA endpoints** | **PARTIAL** | Full-text PDF downloads: Chalmers (`hoier2018`, `holmberg2024`), MDPI (`seidahmed2017`, `saketi2019`, `baskutis2026`), BIPM (`JCGM 100:2008`, `JCGM 106:2012`), KU Leuven (`collins2024`), BMJ free HTML (`riley2020`) | Respects boundaries: **HTTP 403** on ScienceDirect (`bushlya2024`), Lund Portal (`bushlya2024`), Padua handle (`bertolini2023`); **Cloudflare challenge** on `iso.org`; **404** on Keele (`riley2019_cont`). None bypassed! |
| **Scopus** | **NO** | Not accessed (no institutional API/subscription available) | **Mandatory follow-up** before journal submission |
| **Web of Science (WoS)** | **NO** | Not accessed (no institutional API/subscription available) | **Mandatory follow-up** before journal submission |
| **Semantic Scholar** | **NO** | Not queried this run (OpenAlex + Crossref covered structured API queries) | Optional supplement |
| **Shadow libraries (Sci-Hub, LibGen, etc.)** | **NEVER** | Explicitly prohibited | Strictly zero access |

---

## 2. Exact Reproducible OpenAlex API Queries (Run 2026-12-27)

Endpoint template: `https://api.openalex.org/works?search={query}&per-page=10&sort=relevance_score:desc`  
Date filter: none (all years through 2026-12-27).

| ID | Topic Coverage | Exact Query String | Total Hits | Top Screened Relevant Records |
|---|---|---|---|---|
| `Q01` | Flank wear before/after etching, adhered material | `turning flank wear etching before after adhered material` | **394** | Hoier 2018 (`10.1016/j.procir.2018.08.239`), Saketi 2019 (`10.3390/ma12172822`), Alagan/Hoier 2019 (`10.1016/j.wear.2019.05.037`), Latifzada 2013, Hoier 2019 thesis |
| `Q02` | Deposit removal & optical wear bias | `flank wear measurement bias adhered material deposit removal carbide` | **138** | Parsi 2020 (`10.1007/s42452-020-03570-9`), McMaster 2016 thesis (`10.71548/25287`), 2023–2026 coating/wear studies |
| `Q03` | BUE & optical flank wear error / uncertainty | `built-up edge optical flank wear measurement error uncertainty` | **752** | Latifzada 2013, 2026 uncertainty-propagation paper (`10.47813/2782-2818-2026-6-4-2018-2026`), 2026 milling review |
| `Q04` | Chemical etching & carbide binder/cobalt leaching | `chemical etching cobalt leaching cemented carbide cutting tool wear` | **110** | Kretschmer 2023 (`10.1016/j.surfcoat.2023.129914` — selective stripping on WC-Co with NaOH!), bio-acid Co leaching (`10.3389/fenvc.2023.1216245`) |
| `Q05` | Automated flank-wear segmentation + BUE occlusion | `automated flank wear segmentation built-up edge occlusion adhesion` | **5** | Pan et al. 2026 *MaskLenNet* (`10.3390/jmmp10080286` — end-milling, tool-disjoint split) |
| `Q06` | Edge registration before/after cleaning/BUE | `image registration flank wear before after cleaning BUE` | **22** | *MaskLenNet* 2026; off-topic cleaning/pump papers |
| `Q07` | Deposit-aware inspection & cleaning decision rules | `tool wear inspection decision rule deposit cleaning uncertainty` | **3,742** | Mostly off-topic (AM defect inspection, pipeline, sewer); **zero** top-6 carbide-turning deposit-cleaning decision-rule papers |
| `Q08` | Wear-label corruption / label noise | `tool wear label noise corruption uncertainty measurement error` | **1,420** | Zhang et al. 2026 (`10.3390/machines14070826` — interval-guided multimodal wear); mostly healthcare/wearable off-topic |
| `Q09` | Uncertainty-aware CV wear segmentation | `uncertainty-aware tool wear vision optical segmentation` | **3,823** | Tandler & Möhring 2026 (`10.1007/s11740-026-01477-9` — band sawing zone-resolved optical wear); *MaskLenNet* 2026 |
| `Q10` | ISO 3685 0.3 mm threshold validity | `ISO 3685 0.3 mm flank wear criterion carbide turning validity` | **62** | Pusma Jurado 2026 (`10.3390/machines14111378`), Coatings 2022 (`10.3390/coatings12070974`), turning wear papers |

### Follow-up targeted OpenAlex queries (2026-12-27)
- `Effect of Cutting Insert Shape and Roughness on Built-Up Edge Formation AISI 316L` → surfaced **Baskutis et al. (2026)**, *Coatings* 16(9):1117 (`10.3390/coatings16091117`, CC BY 4.0, 40% aqueous FeCl₃ etching).
- `before and after etching flank wear width VB carbide turning` → surfaced Hoier 2018, Alagan/Hoier 2019 (`10.1016/j.wear.2019.05.037`), Parsi 2020, Latifzada 2013, 2026 cermet/carbide comparison (`10.1007/s00170-026-18648-8`).

---

## 3. Exact Reproducible Web Searches (`search_web`, 2026-12-27)

1. `"ISO 8688-2" "16092" OR "16085" site:iso.org` → caught `16085` = ISO/IEC/IEEE 16085 (risk management), `16092` = ISO 8688-2:1989!
2. `"ISO 8688-2:1989" "16085" OR "16092"` → confirmed `16092` for ISO 8688-2:1989.
3. `"ISO 3685" "1993" "9151" site:iso.org` → confirmed `9151` for ISO 3685:1993.
4. `"ISO 14253-1" conformity assessment decision rules site:iso.org` → verified 2017 ed., 3-zone guard-band rule.
5. `"ISO 8688-2:1989" "7.5" "etching" OR "fingernail" OR "built-up"` → verified clause 7.5 soft-tool removal ("thumb nail", plastic, wood) and etching restriction.
6. `"ISO 3685" "0.3" "VB" "VB_B" "VB_Bmax" "VB_C" "VB_N" wear criteria` → verified Zone B/C/N metrics and baseline limits.
7. `"0.3 mm" "ISO 3685" "not universal" OR "too high" OR "conservative" OR "finishing" "surface roughness" "flank wear" criterion` → verified finish-turning roughness caveat and roughing practice.
8. `"JCGM 106:2012" DOI "10.59161" OR site:bipm.org "JCGM 106"` & `"JCGM 106:2012" "guard band" "8.3" "acceptance" "rejection" "consumer" "producer"`.
9. `"bushlya" "10.1016/j.cirp.2024.04.061" OR "Effect of ageing on machining performance of grey cast iron" "Fig. 6" OR "etch"`.
10. `"bertolini" "10.1016/j.wear.2023.204785" OR "ultrasonic vibration-assisted turning of SiC-reinforced" "etch"`.
11. `"flank wear" "before and after" ("etching" OR "removal" OR "cleaning") ("bias" OR "error" OR "difference") turning carbide`.
12. `"cobalt leaching" OR "binder leaching" "acid" OR "NaOH" OR "etching" cemented carbide cutting tool wear measurement`.
13. `"built-up edge" OR "adhered material" "occlusion" OR "unreliable" OR "uncertainty" automated flank wear measurement optical`.
14. `"flank wear" "registered" OR "image registration" "before and after" ("cleaning" OR "etching" OR "removal" OR "BUE")`.
15. `"label noise" OR "label corruption" OR "noisy labels" "flank wear" OR "tool wear" prediction monitoring`.
16. `"Holst" "10.18154/RWTH-2025-01423" "2.4668" OR "Inconel" OR "tool steel" "30" "12"` & `"2.4668" "Holst" "ball-end" OR "Makino D500" OR "RWTH" "30" "12"` → confirmed `2.4668` = Inconel 718 (catching V2's `Tool steel` error!).
17. `site:mdpi.com ("before and after etching" OR "before etching" "after etching") "flank wear" OR "BUE" cutting tool insert SEM`.
18. `("tool wear" OR "flank wear") ("deposit" OR "BUE" OR "adhered") ("uncertainty" OR "bias" OR "measurement error") ("decision rule" OR "cleaning" OR "inspection")`.
19. `("flank wear" "before etching" "after etching") OR ("VB" "before and after etching") OR ("adhered material" "overestimate" "flank wear")`.
20. `"Effect of Cutting Insert Shape and Roughness on Built-Up Edge Formation When Cutting Steel AISI 316L" mdpi FeCl3`.

---

## 4. Inclusion / Exclusion Criteria & Screening Summary

### Inclusion Criteria
- Primary experimental metal-cutting studies examining flank wear optical measurement, BUE/BUL/adhered workpiece material, chemical/mechanical deposit removal, edge datum/registration, observer/remount measurement error, or automated occlusion/uncertainty-aware wear vision.
- Turning studies are primary; milling/sawing/gear-cutting studies and standards are included **only if explicitly process-tagged as analogies**.
- Foundational metrology & statistical standards/papers (`JCGM 100`, `JCGM 106`, `ISO 14253-1`, Riley 2019/2020, van Smeden 2019, Collins 2024).

### Exclusion Criteria
- Laser/tool reconditioning or coating-stripping for recycling (except retained as chemical-attack context, e.g., Kretschmer 2023).
- Non-wear endpoints only (surface roughness only, chip morphology only, chatter stability only).
- Non-metal-cutting domains surfaced by broad keyword matches (healthcare, sewer/pipeline, gear pumps, road markings).
- Duplicate records, unverified preprints (when used for claims), and shadow-library copies.

### Screening Outcome (This Independent Audit)
- **Total OpenAlex records counted (un-deduplicated):** 10,468 across `Q01`–`Q10` (high noise in `Q07`–`Q09` because OpenAlex full-text search matches generic terms like "uncertainty", "inspection", "decision rule").
- **Top-ranked hits screened (10 queries × 6–10 hits + 2 targeted queries + 20 web searches):** ~95 titles/abstracts screened.
- **Full-text legally downloaded & audited this run:** 11 documents (`hoier2018`, `holmberg2024`, `seidahmed2017`, `ahmed2017`, `jcgm100`, `jcgm106`, `riley2019_bin`, `riley2020_bmj`, `vansmeden2019`, `collins2024`, `saketi2019`, `baskutis2026` — 12 total!).
- **Key screening caveat:** Because Scopus and Web of Science were **not** accessible, and `bushlya2024ageing` / `bertolini2023uvat` remain gated at HTTP 403, the negative claim *"no published study combines (i)–(iv)"* is **NOT yet exhaustively proven**. Completing a dated Scopus/WoS search and browser/library retrieval of those two papers is mandatory prior to journal submission.
