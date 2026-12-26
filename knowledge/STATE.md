# Research state

**27 December 2026 · Post-grilling 9-page proposal.** [CNC-TURNING-PROPOSAL.pdf](../output/pdf/CNC-TURNING-PROPOSAL.pdf) and its [source ZIP](../output/pdf/CNC-TURNING-PROPOSAL-SOURCE.zip) were revised to resolve every actionable flaw from the 27 December Claude grilling review (see [proposal README](../docs/bachelors-proposal/README.md)) and published under tag `proposal-2026-12-27`. No physical inserts have been collected, turned, treated or measured.

Open [PROGRESS.md](../PROGRESS.md) for queue history, tests, reviewers and timing. [START-HERE.md](../START-HERE.md) explains the study, workflow and newcomer prompt.

## Done this session

- Rewrote the proposal to **9 balanced A4 pages** (*When Must a Turning Insert Be Cleaned Before Flank Wear Is Measured?*): estimation framing (replacing mis-specified superiority power against `±15 µm` with 95% CI half-width sizing + pre-specified TOST 90% CI), folded-normal noise floor & excess spread `σ_exc`, dropped inconsistent H2, ordered decision flowchart (`Fig. 3`), Track A (fresh inserts, 2 speeds) / Track B (named supplier, ≥20 photos), leave-one-insert-out cleaning rule + soft-mechanical check, register-once `p_j` + `k=2/3` + subset `W2` efficiency, paired-difference GUM budget (Table IV), station-level missingness bounds, 16-week schedule, provisional budget, risk register with fallbacks, EHS safety section, conclusion/contributions, and demoted `D` algebra in Appendix A.
- Updated [scripts/deposit_contrast.py](../scripts/deposit_contrast.py) and [scripts/test_deposit_contrast.py](../scripts/test_deposit_contrast.py) (stdlib-only, **9/9 unit tests pass**) to verify folded-normal floors, margin power (`2.5% / 23.9% / 70.5%`; `n=57 / 227`), control-gate false-fail rates (`12.1% / 29.2%`), paired-difference GUM budgets (`U = 10.13 / 11.66 / 21.76 µm`), station-level bounds (`±0.27` vs. `±18.0 µm`), and workload (`87,912 → 15,642 / 6,468` clicks).
- Added 9 sources to [library.bib](../refs/library.bib), [SOURCES.md](SOURCES.md), and [CLAIMS.md](CLAIMS.md) (C218–C226), with cards for [bushlya2024ageing](cards/bushlya2024ageing.md) and [bertolini2023uvat](cards/bertolini2023uvat.md); re-ran `verify_refs.py` ([ref-check.md](reviews/ref-check.md): **77/84 OK**, all 6 new journal DOIs OK, 7 documented exceptions). All **24** proposal citations resolve to verified claim rows (15 full-text/reproduced, 9 abstract/catalogue-level, 0 missing).
- Rebuilt PDF/ZIP with zero warnings/overflows, inspected all 9 pages, and checked `research.py check`, `progress --check`, and standalone ZIP rebuild parity.

## Resume here

1. Read [AGENTS.md](../AGENTS.md), this file and the last three [log entries](LOG.md). Tag `proposal-2026-12-27` publishes `scripts/deposit_contrast.py`, `scripts/test_deposit_contrast.py`, and the 9-page proposal on GitHub (note: the repo also hosts earlier exploratory vibration/damping archives).
2. Complete human library/lab steps before pilot start: fill [metadata.tex](../docs/bachelors-proposal/metadata.tex) (names, institution, supervisor); open **ISO 3685:1993** (\S8.3, Annex G), **Bushlya 2024** (Fig. 6b, PDF 403), and **Bertolini 2023** (etching method, PDF 403) legally via library/browser; run a dated **Scopus/WoS** search; triage the 6 optical/adhesion `maybe` items in [SOURCES.md](SOURCES.md) (`ahmed2019structures`, `jurkovic2005ccd`, `holst2022pipeline`, `thakre2019vision`, `ercetin2024processing`, `mian2019sampling`).
3. Lock Track A (lathe, steel bar, ISO insert, 2 speeds, 1-day trial) or Track B (named supplier, ≥20 intake photos), EHS/SDS/fume-hood sign-off, microscope/3D/SEM-EDS bookings, budget quotes, reader consent, and confirmation of `δ = 15 µm`.
4. Decide whether to delete unused legacy files (`02-process.tex`, `02-monitoring.tex`, `04-objectives.tex`, `09-register.tex`) left on disk per Rule 8. All 12 queue items remain complete; M05 remains on hold pending preconditions and independent design review.

## Current evidence and blockers

- **Proposal evidence:** 24 verified citations (15 full-text/reproduced, 5 foundational statistical/metrology works, 2 ISO standards at catalogue/preview level, 2 OA-403 turning papers at abstract level); 0 unverified.
- **Library totals:** 209 [screened records](SOURCES.md) (87 included, 81 pending, 41 excluded); 80 carded; [226 verified claims](CLAIMS.md) (174 full-text/reproduced, 52 abstract/catalogue-level, 0 unverified); [ref-check.md](reviews/ref-check.md) 77/84 OK (7 documented exceptions).
- **Unchanged computational archive:** 36 hypotheses, 26 with results and 10 on hold; 40 registered plans, 36 results (33 double-reviewed, 3 historical; 17 positive, 11 negative, 7 inconclusive, 1 invalid). See [jury audit](reviews/jury-2026-12-27/audit.md).
- **Blockers:** ISO 3685 / Bushlya 2024 / Bertolini 2023 full texts; Scopus/WoS search; lathe/shop/EHS/instrument/SEM-EDS access and quotes; reader consent; human brief/venue selection. [Machines special issue](../docs/venues.md) closes 31 March 2027 (94 days). Desktop stage token usage remains UNKNOWN.
