# V3 Reproducible Research Package (`v3/`)

Independent, CPU-only metrology, statistical-design, public-dataset, and computational-audit overhaul of the V2 turning flank-wear deposit-interference proposal (baseline tag `proposal-2026-12-27`, commit `0f1c25c`).

> **Current Reality Check (2026-12-27):** **NO confirmed physical lab access today**, and **zero public paired before/after deposit-removal turning datasets exist**. This package delivers full mathematical, statistical, optical, benchmark, and protocol rigor *without* fabricating physical results or claiming an industrially validated shop-floor cleaning rule.

---

## Quick Start (Cross-Platform)

The [LaTeX build](../docs/bachelors-proposal-v3/README.md) needs no datasets. For tests, first restore the public inputs under `data/public/` and check the [registry](data/dataset_registry.csv) against the [audit](data/quality_audit.md). A clean Git checkout excludes those inputs. The vision tests need all four ExtraDrey TARs including `CT002_3.tar`, the label definition, both Zenodo datasets and ELTE metadata. E14 needs the pinned Vicomtech CSV.

Run from the **repository root** (`btp-auto-research/`):

- **macOS / Linux (project `.venv`):**
  ```bash
  # 1. Run all 7 pytest suites (79 tests)
  bash v3/run_all_tests.sh

  # 2. Verify all JSONs, manifest paths, Markdown links, CSV/JSON parity, secrets & git hygiene
  ../.venv/bin/python v3/verify_artifacts.py
  ```
- **Windows (PowerShell):**
  ```powershell
  # Adjust path if venv lives elsewhere (e.g. .venv\Scripts\python.exe)
  py -3.12 -m venv .venv
  .venv\Scripts\python -m pip install -r v3\requirements.txt
  # Separate processes keep the two different common.py modules isolated.
  foreach ($suite in @('stats', 'uncertainty', 'data', 'experiments/e04_registration',
      'experiments/e05_e07_vision', 'experiments/e08_e09_e14_sim',
      'experiments/e13_cleaning_rule')) {
      .venv\Scripts\python -m pytest -q "v3/$suite"
      if ($LASTEXITCODE -ne 0) { throw "Failed suite $suite" }
  }
  .venv\Scripts\python v3\verify_artifacts.py
  ```

Exact package pins are in [requirements.txt](requirements.txt) (Python `3.12.16`, CPU-only; no PyTorch/GPU required). Raw downloaded archives (`3.28 GB`) live in gitignored `data/public/` and are verified never to be tracked in git.

---

## Top-Level Package Map

| File / Directory | Purpose |
|---|---|
| [RESULTS_SUMMARY.md](RESULTS_SUMMARY.md) | Concise cross-experiment synthesis (`E01`–`E14`), `E04` vs `E05` scale-bar reconciliation, `4/42` vs `4/30` fix, and consolidated negative findings. |
| [experiment_manifest.json](experiment_manifest.json) | Machine-readable master manifest for all 14 experiments (commits, seeds, runtimes, test counts, statuses, outputs, reproduction commands). |
| [CHANGELOG.md](CHANGELOG.md) | Structured `V2 (0f1c25c) → V3` change log covering every blocker, citation bug, code fix, and new Wave 1–4 deliverable. |
| [RESEARCH_INTEGRITY.md](RESEARCH_INTEGRITY.md) | Data provenance, license flags, non-overclaim rules, AI-assistance disclosure, limitations, and epistemic guardrails. |
| [requirements.txt](requirements.txt) | Exact pinned dependencies dumped from the active `.venv` via `importlib.metadata`. |
| [run_all_tests.sh](run_all_tests.sh) | Executes all 7 pytest suites and reports exact pass/fail totals and elapsed time. |
| [verify_artifacts.py](verify_artifacts.py) | Verifies JSON validity, manifest/link existence, `issue_tracker` & `dataset_registry` parity, secret scanning, and `git ls-files data/public` cleanliness. |
| [design/](design/baseline_audit.md) | Blocker A/B/D resolutions, `decision_flowchart_v3.mmd`, and updated [issue_tracker.md](design/issue_tracker.md) / [issue_tracker.json](design/issue_tracker.json). |
| [lit/](lit/evidence_matrix.md) | Independent source verification, `ISO 8688-2` URL fix (`16085→16092`), `Holst 2025` material fix, `standards_applicability.md`, `prior_art_matrix.md`, `novelty_challenge.md`. |
| [data/](data/quality_audit.md) | Public dataset audit (`3.28 GB`), `dataset_registry.{csv,json}`, specimen-grouped `schema.py`, contact sheets, and `test_data.py` (`12` tests). |
| [stats/](stats/REPORT.md) | `E01` TOST control gate, `E02` DiD sizing + Riley (2020) audit, `E11` tolerance sweep, and `test_stats.py` (`12` tests). |
| [uncertainty/](uncertainty/REPORT.md) | `E03` 16-term correlated GUM, `E12` 3-state guard-band labels, `E10` MNAR bounds & 7-state taxonomy, and `test_uncertainty.py` (`19` tests). |
| [protocol/](protocol/physical_protocol.md) | Mechanical/tribological analysis, 18-step SOP, 8 pilot gates, INR budget estimates, recording Forms P0–P6, and completed [track_comparison_framework.md](protocol/track_comparison_framework.md). |
| [experiments/e04_registration/](experiments/e04_registration/REPORT.md) | `E04`: exact baseline failure reproduction, scale-bar pollution diagnosis, synthetic & longitudinal benchmarks (`7` tests). |
| [experiments/e05_e07_vision/](experiments/e05_e07_vision/REPORT.md) | `E05` scale/station engine, `E06` segmentation & IoU-vs-µm mismatch, `E07` deposit audit & OOD shift (`11` tests). |
| [experiments/e08_e09_e14_sim/](experiments/e08_e09_e14_sim/REPORT.md) | `E08` optical/geometric sim, `E09` morphology & signed cancellation, `E14` Vicomtech label corruption (`10` tests). |
| [experiments/e13_cleaning_rule/](experiments/e13_cleaning_rule/REPORT.md) | `E13` exploratory cleaning-rule benchmark & 5-state `SafeCleaningRuleWrapper` (`8` tests). |

---

## Reproducing Individual Experiments

Exact single-command invocations for every experiment (`E01`–`E14`) are listed in [experiment_manifest.json](experiment_manifest.json) and [RESULTS_SUMMARY.md](RESULTS_SUMMARY.md). Runtime totals:
- Fast CPU suites (`E01, E02, E03, E05–E09, E10–E14`): `~352 s` total (`~5.9 min`).
- Full `E04` ExtraDrey benchmark (`reproduce_baseline` + `diagnosis` + `real_longitudinal` + `synthetic_benchmark`): `~1,105 s` (`~18.4 min`), streaming read-only from TAR archives without extracting `3.18 GB` to disk.
- The seven suites passed all 79 tests on Windows with Python 3.12.10 and the pinned dependencies on 28 December 2026. This checks the software and selected stored outputs. Full benchmark runs are separate.

---

## Track Status & Recommended Next Step

See the completed 8-criterion matrix in [track_comparison_framework.md](protocol/track_comparison_framework.md):
- **Primary conditional target:** **Track 2** (Computational + Limited Physical Pilot) *only if* written lab/microscope/EHS access is secured before supervisor milestone M1.
- **Guaranteed fallback:** **Track 3** (Computational-Only) — 100% reproducible today with zero external hardware dependencies and strict prohibition on physical causal-bias or shop-floor cleaning-rule claims.
