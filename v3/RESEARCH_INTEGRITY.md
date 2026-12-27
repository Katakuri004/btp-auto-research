# Research Integrity, Provenance & AI-Assistance Statement (`v3/`)

**Audit date:** 2026-12-27 · **Package:** `v3/` (`feat/v3-metrology-overhaul`) · **Baseline:** `proposal-2026-12-27` (`0f1c25c`)

---

## 1. Epistemic Honesty & Non-Fabrication Commitments

1. **Zero physical turning experiments executed:** No lathe, carbide insert batch, microscope, stage micrometer, chemical etching hood, 3D profilometer, or SEM-EDS booking has been secured or run. **Zero fabricated lab measurements, vendor quotes, EHS approvals, or institutional sign-offs appear anywhere in `v3/`.**
2. **Clear labelling of synthetic vs. real data:**
   - **Analytical / MC / Simulation (`E01–E03, E08–E13`):** All planning SDs, ICCs, latent shift distributions, BUE spike profiles, remount proxies, and synthetic deposit geometries are explicitly marked as *planning priors / model-based operating characteristics* — never shop-floor prevalences or observed insert data.
   - **Public Archive Audits (`E04–E07`):** Evaluated strictly on checksum-verified CC0 / CC BY 4.0 datasets (`extradrey-v1`, `zenodo-19239341`, `ctu-20696006`, `elte-tcm-46k`) with strict parent-tool/insert-prefix grouping (`assert_no_specimen_leakage()`).
   - **Native-Unit Discipline (`E05, E14`):** Zero `µm` conversions are fabricated where calibration metadata is missing or unconfirmed (`zenodo-19239341` kept strictly in `px`-space; `vicomtech-wear` `Vb` kept strictly in native units with `si_conversion_applied=false`).
   - **Image-Bar Calibration Caveat (`E04, E05`):** Both `1.00955 / 1.51232 µm/px` (`E04`) and `1.0021 / 1.4877 µm/px` (`E05`) derive from a burned-in `100 µm` software graphic overlay — **NOT** a NIST/ISO-traceable stage micrometer.
3. **Mandatory reporting of negative & inconclusive results:** Failed baselines (`0/11` registration, `Otsu 190.2 µm`, `ELTE AUROC = 0.203`, `0` `Adhesion=255` masks, `E13` shift collapse, `TUR < 1` at `δ ≤ 10 µm`, `93.2%` guard-band indeterminacy) are retained prominently in [RESULTS_SUMMARY.md](RESULTS_SUMMARY.md) and [experiment_manifest.json](experiment_manifest.json).
4. **Safety-first operational default:** No `no-clean ok` exit exists anywhere in V3. Per [blocker_D_safe_rule.md](design/blocker_D_safe_rule.md) and `E13`, the default policy remains: *"No reliable cleaning-skip rule is established. Retain the existing approved shop inspection practice."*
5. **Reagent safety exclusion:** Hydrofluoric acid (`40% HF`, Saketi et al. 2019) is explicitly excluded from the proposed protocol due to severe chemical hazard; unverified hot `37% HCl` (`~75 °C, 1 h`, Holmberg et al. 2024) is flagged for Co-binder leaching risk.

---

## 2. Public Data Provenance, Access Boundaries & Licences

- **Git hygiene:** Raw public archives (`3.28 GB` in `data/public/`) are gitignored (`git ls-files data/public` verified empty by [verify_artifacts.py](verify_artifacts.py)).
- **Legal access only:** Zero paywall bypasses, CAPTCHA solving, shadow libraries, or HTTP 403 circumventions were attempted. Externally gated items remain explicitly flagged `externally_blocked` in [issue_tracker.md](design/issue_tracker.md) / [issue_tracker.json](design/issue_tracker.json):
  - `LIT-01` — Bushlya et al. (2024), HTTP 403 (Fig. 6b `TO-VERIFY-IN-LIBRARY`)
  - `LIT-02` — Bertolini et al. (2023), HTTP 403 (etching recipe `TO-VERIFY-IN-LIBRARY`)
  - `LIT-03` — `ISO 3685:1993`, copyrighted standard unread (§8.3 / Annex G)
  - `LIT-04` — Dated Scopus / Web of Science systematic search pending library access
  - `DATA-04` — `zenodo-22098899`, restricted access
  - `DATA-05` — `matwi-kuleuven`, institutional SSO required
- **Licence restrictions:** `hoier2018topography` (`10.1016/j.procir.2018.08.239`) is **`CC BY-NC-ND 4.0`** (NoDerivatives — no cropped/adapted figure reuse!). `extradrey-v1` is `CC0`; `zenodo-19239341`, `ctu-20696006`, `elte-tcm-46k`, `nonastreda-hf` are `CC BY 4.0`; `vicomtech-wear` is `CC BY-SA 4.0` per README.

---

## 3. Code & Reproducibility Safeguards

- Deterministic PRNG seeds recorded in every experiment JSON and consolidated in [experiment_manifest.json](experiment_manifest.json) (exception: `E11` uses deterministic 1D numerical quadrature).
- Cross-platform CPU-only environment pinned in [requirements.txt](requirements.txt) (`Python 3.12.16`).
- Minor cross-platform numerical drift documented transparently (`E04` SIFT/RANSAC build differences between Windows `CPython 3.12.10` and macOS `CPython 3.12.16` caused ±1–31 inlier jitter with **100% verdict parity**).
- Automated checks enforced by `bash v3/run_all_tests.sh` (`78 passed, 0 failed`) and `../.venv/bin/python v3/verify_artifacts.py` (JSON parse, link/path existence, MD/JSON & CSV/JSON parity, secret scan, `data/public` git-tracking check).

---

## 4. AI-Assistance Disclosure *(Non-Equivalence to External Peer Review)*

Portions of V3 code authoring, analytical derivations, simulation scripts, public-dataset auditing, bibliographic metadata verification, plotting, and documentation synthesis were produced with multi-agent LLM assistance operating locally inside this repository (`feat/v3-metrology-overhaul`), with automated pytest verification (`78/78` passing), SHA-256/MD5 archive verification, and cross-file parity verification.

**Crucial disclaimer:**
- AI-generated verification, unit tests, and internal audits are **NOT equivalent to independent human peer review, faculty/supervisor sign-off, institutional EHS approval, or accredited laboratory calibration**.
- Before formal thesis submission or journal publication, every cited full text (especially `LIT-01..03`), statistical assumption, tolerance choice (`δ`), safety rule, and physical protocol step must be reviewed and signed off by the student author(s) and academic supervisor.
- No secrets, credentials, or personal tokens are stored in this repository (`verify_artifacts.py` scans all `v3/` text files).
