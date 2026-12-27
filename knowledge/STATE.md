# Research state

**28 December 2026 · Writing and verification.** [Version 3 LaTeX proposal](../output/pdf/CNC-TURNING-PROPOSAL-V3.pdf) · [Source ZIP](../output/pdf/CNC-TURNING-PROPOSAL-V3-SOURCE.zip) · [Build guide](../docs/bachelors-proposal-v3/README.md). The current study asks how removing adhered material affects optical flank-wear readings on carbide turning inserts. The team has measured no paired physical specimens.

## Done this session

- Fast-forwarded main from `0f1c25c` to PR #3 at `60a0ba4`. Read the [V3 change log](../v3/CHANGELOG.md), [14-study summary](../v3/RESULTS_SUMMARY.md), [corrections](../v3/review/CORRECTION_REPORT.md) and [decision memo](../v3/review/FINAL_DECISION_MEMO.md).
- Built 19 A4 pages with pdfLaTeX and Biber. Removed overflows and blank identity labels, tightened three diagram margins and corrected four dataset references. The standalone ZIP reproduced the page text and layout. Preserved the [original Chrome edition](../docs/bachelors-proposal-v3/CNC-TURNING-PROPOSAL-V3.pdf) and [9-page V2](../output/pdf/CNC-TURNING-PROPOSAL.pdf).
- Checked 41 V3 bibliography entries, including 34 cited. The [metadata report](reviews/v3-ref-check.md) covers 31 automatic matches and 10 manually checked exceptions. This does not establish claim-level coverage for V3.
- Passed all 79 tests across seven separate processes on Windows with Python 3.12.10 and the pinned packages. Restored required public inputs from matching local partial files and publisher downloads under ignored `data/public/`. These were unit and integration checks, not full reruns of all benchmarks.

## Resume here

1. Read [AGENTS.md](../AGENTS.md), the last three [log entries](LOG.md) and the [track comparison](../v3/protocol/track_comparison_framework.md). The [existing queue](../PROGRESS.md) is unchanged. All 12 assignments remain complete. M05 is on hold.
2. At M1 the team must confirm written lab, microscopy and EHS access for Track 2 (limited pilot) or select Track 3 (computational study). Match the title and [author fields](../docs/bachelors-proposal-v3/metadata.tex) to the approved track. Track 1 requires later pilot gates, a funded plan and independent review.
3. Reconcile V3-specific statements with [CLAIMS.md](CLAIMS.md) and the [V3 evidence matrix](../v3/lit/evidence_matrix.md) before submission. Resolve outstanding [review issues](../v3/design/issue_tracker.md), full-text gaps and the proposed tolerance. Keep the cleaning rule exploratory.

## Earlier library and experiment counts

- **Library totals:** 209 [screened records](SOURCES.md) (87 included, 81 pending, 41 excluded); 80 carded; [226 verified claims](CLAIMS.md) (174 full-text/reproduced, 52 abstract/catalogue-level, 0 unverified); [ref-check.md](reviews/ref-check.md) 77/84 OK (7 documented exceptions).
- **Unchanged computational archive:** 36 hypotheses, 26 with results and 10 on hold; 40 registered plans, 36 results (33 double-reviewed, 3 historical; 17 positive, 11 negative, 7 inconclusive, 1 invalid). See [jury audit](reviews/jury-2026-12-27/audit.md).
- **Blockers:** ISO 3685 / Bushlya 2024 / Bertolini 2023 full texts; Scopus/WoS search; lathe/shop/EHS/instrument/SEM-EDS access and quotes; reader consent; human brief/venue selection. [Machines special issue](../docs/venues.md) closes 31 March 2027 (93 days). Desktop stage token usage remains UNKNOWN.
