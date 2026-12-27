# Rejected, Restricted, and Excluded Public Datasets

**Date:** 2026-12-27 · Companion to [dataset_registry.csv](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/data/dataset_registry.csv) and [quality_audit.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/data/quality_audit.md).

## 1. Access-Restricted / Blocked Candidates

| Dataset | Source / DOI | Verified Status | Contact / Next Step |
|---|---|---|---|
| **AISI 1045 dry-turning cutting-edge topographies** | `https://doi.org/10.5281/zenodo.22098899` | **Restricted (`access_right: restricted`, `files_count: 0`)**. No embargo date or access conditions specified in Zenodo API response (`2026-08-25`). | Alexander Müller, Rheinland-Pfälzische Technische Universität Kaiserslautern-Landau, ORCID `0009-0004-5099-6296`. High-value future request candidate (confocal turning edge topographies). |
| **MATWI — KU Leuven** | `https://doi.org/10.48804/GK6LHH` | **Institutional SSO gated**. Both Dataverse API and DOI redirect to `https://idp.kuleuven.be/idp/profile/SAML2/Redirect/SSO` (HTTP 200 HTML login page, not open anonymous JSON/download). | Docs saved locally (`data/public/matwi-docs/`). Milling domain only (17 tools, 1,663 measurements; docs note sensor-image sync errors). Request via KU Leuven EAVISE only if external milling validation is prioritized. |
| **Built-up Edge Formation (Mendeley)** | `https://data.mendeley.com/datasets/jgxk6sdttm/2` | **Inaccessible via API**. Mendeley API returned HTTP 200 with `name: None`, `files: []`. | Manual browser verification required if spreadsheet BUE observations are ever needed. |
| **Zenodo 24670251** | `https://zenodo.org/records/24670251` | **Embargoed** (`0.00 MB` accessible; hybrid analytical–FE cutting power/wear). | Re-check after embargo lifts. |

## 2. Open Candidates Rejected / Not Downloaded Full

| Dataset | Source | Reason for Rejection / Deferral |
|---|---|---|
| **ExtraDrey full 194.24 GB release** (`66` other `.tar` archives) | `https://doi.org/10.15480/882.17237` | Exceeds disk/time budget (`<4–6 GB` target). Downloaded targeted `CT017_1`, `CT018_1`, `CT019_1` (SE005/C2839 subgroup) + `CT002_3` mask reference (`3.18 GB` total). Additional small archives (`CT007_1..4`, ~78 MB each) can be pulled later if more sparse `Mask/` examples are needed. |
| **ELTE-TCM-46k full 418.88 GB raw TIFFs** | `https://huggingface.co/datasets/alirezafalah/ELTE-TCM-46k` | External rotating-tool domain only (`0` turning inserts); `masks_tilted.tar.gz` are **whole-tool silhouette masks, NOT deposit masks**; only `4/115` tools are `deposit`. Kept metadata + 20 preview samples (`5.12 MB`). |
| **Nonastreda full multimodal archive** | `https://huggingface.co/datasets/hubtru/nonastreda` | External milling domain (`10` tools); `flank_wear` unit unconfirmed in README. Kept `README.md`, `metadata.csv`, and 6 sample `tool/` JPGs (`4.45 MB`). |
| **Zenodo 15551212** (Ti6Al4V dry machining partial xlsx) | `https://doi.org/10.5281/zenodo.15551212` | Partial tabular spreadsheet (`32 KB`); no images, masks, or deposit metadata. |
| **Zenodo 6505073** (14.1 GB AE/machining quality) | `https://zenodo.org/records/6505073` | 14.1 GB raw acoustic-emission/process blob; outside optical flank-wear deposit scope. |
| **Zenodo 21845441** (2.38 GB 64 kHz end-mill vibration) | `https://zenodo.org/records/21845441` | Milling high-frequency vibration only; no optical/deposit data. |
| **GitHub `claudiotancredi/Tool-wear-classification`** | `https://github.com/claudiotancredi/Tool-wear-classification` | Student course project (175 MB, BSD-3-Clause) lacking peer-reviewed provenance, calibration, or specimen grouping documentation. |
| **GitHub `katulu-io/uniwear-dataset`** | `https://github.com/katulu-io/uniwear-dataset` | Secondary tabular aggregator (GPL-3.0, 18 MB) with no raw optical images or deposit labels; prefer primary DOI sources. |

## 3. Search Coverage Note

Repositories queried via live API/web search on `2026-12-27`: **TUHH TORE DSpace API**, **Zenodo REST API** (`type=dataset` queries for `"flank wear"`, `"tool wear" turning`, `"built-up edge"`, `"cutting insert" wear`, `"segmentation" "tool wear"`), **Hugging Face Datasets API**, **KU Leuven Dataverse / RDR**, **Mendeley Data API**, **GitHub REST API**. Commercial/institutional gated portals (e.g., private IEEE DataPort / restricted institutional repositories) were not bypassed.
