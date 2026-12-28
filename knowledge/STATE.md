# Research state

**29 December 2026 · Experiments, writing and review.** [Hidden-boundary network: results](../hidden_boundary/RESULTS.md) · [DTU proposal, Version 8](../output/pdf/CNC-TURNING-PROPOSAL-V8.pdf) · [Editable source ZIP](../output/pdf/CNC-TURNING-PROPOSAL-V8-SOURCE.zip) · [Rebuild](../docs/bachelors-proposal-v8/README.md) · [Version 7](../output/pdf/CNC-TURNING-PROPOSAL-V7.pdf) · [Evidence checks](reviews/proposal-v6.md) · [Six-page preprint](../output/pdf/CNC-TURNING-PROPOSAL-V5.pdf)

The proposal asks how much metal at the cutting edge changes the mean and the largest flank wear width. Public photographs give a first answer. The pilot would test it by cleaning, with clear stretches of the same insert as the control. No physical pairs have been collected. The group confirmed Delhi Technological University. The user authorised the GitHub release of the proposals and sources with student names and roll numbers on 28 December 2026. Keep experimental data local.

## Completed

- Prepared Version 8 of the DTU proposal at the user's request (46 pages, title and paper-by-paper review format of Version 7 kept). It rewrites the literature review with a comparison table and search record, describes the photographs, gives the effect on a whole reading with controls (C271 to C274) and corrects the pilot design. See the [review of both versions](reviews/proposal-v8.md). Not committed. Version 7 is unchanged.
- Corrected a novelty claim. Lazar et al. (2024) already measured the effect of adhered metal on maximum width in four turning images (C270). Version 7, now merged, still says no estimate was found.
- Prepared Version 7 of the DTU proposal (71 pages) with the Version 6 structure. It adds the network test and a photograph study that needs no laboratory. The laboratory pilot is unchanged and waits for access. The draft is unsigned. The user authorised its push to the docs/proposal-v7 branch on 29 December 2026.
- Checked natural pairs, where marked metal is gone at the next visit. The metal seldom covers the lower wear border (C256), so these pairs cannot show a border hidden by a deposit. In the supplied outlines it shifts the visible cutting edge and makes the land look wider (C255). This is a lead from three edges and needs independent readers.
- Trained and tested a [network for the wear boundary under a deposit](../hidden_boundary/RESULTS.md) on public ExtraDrey photographs with simulated patches. It did not beat a straight line drawn from the same photograph: 20.1 against 19.8 µm at hidden points on seven held-out inserts (C254). Both reviews and all scores are in the [run folder](../experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits/REPORT.md).
- Found wear masks for nine ExtraDrey inserts and adhesion masks for three of them (C253). They are usable for reading the visible boundary and for more realistic simulated deposits.
- Prepared the short IEEE-style preprint and a 56-page proposal organised like the supplied departmental report. The eight chapters include 14 pages of methods and 11 pages of preliminary results. No acceptance or signature is claimed.
- Checked ISO 3685 clause 8.2.2, Bertolini's reported adhesion concern and the Parsi cutting precedent. Added NIST and C241–252. [Source check](reviews/ref-check.md).
- Repeated masked matching and annotation controls using 104 verified public photographs. Retained [the Windows outputs](../docs/bachelors-proposal-v6/replication/recheck.json) separately from the original. Two initial-reference decisions changed across 199 comparisons. All 48/49 consecutive and 52/52 cross-magnification results reproduced. One unmasked wrong-edge pair passed only in the repeat run.
- Recomputed geometric, uncertainty and planning examples and checked the blank remount tool. Both standalone ZIPs produced identical rendered pages and layout text to the respective local PDFs. Strict archive, research, queue and progress checks passed.

## Resume here

0. Group review of [Version 8](../docs/bachelors-proposal-v8/README.md). Confirm the supervisor's name, which may be two names run together. The pull request with Version 7 has been merged. Version 8 is on branch `docs/proposal-v8` with its own pull request.
1. Start with [the project rules](../AGENTS.md), this file and the last three entries of [LOG](LOG.md). Edit the [chapter sources](../docs/bachelors-proposal-v8/chapters/) for the report. Keep earlier editions separate.
2. Check the fitted edge line against the unworn photograph or a height map of the three edges. This is the largest gain that needs no laboratory. Matching to the unworn view may fail.
   Then two readers from outside the group read the twelve pairs in Appendix C. Prepare shuffled, coded images first. The group reports a limit of five hours.
3. Obtain human review of the proposed S32750 condition, AlTiN grade, one corner per insert, screening cap, budget and optical tolerances. The [brief](../docs/research-brief.md) is unchanged. The proposed protocol supersedes neither workshop approval nor independent design review.
4. Subject to approvals, qualify the fixture at all eleven stations and run the same-day remount check. Assess compatibility on sacrificial worn material before any treatment. Retain failed readings. Keep physical data local.
5. [Bushlya](cards/bushlya2024ageing.md) remains abstract-only. Verify the full text before adding figure claims. The cause of the two cross-platform fit differences is unresolved. Preserve both records.
6. Do not tune the hidden-part network further on simulated patches. A retest needs real same-edge photographs before and after cleaning and two independent readers, which depend on steps 3 and 4. Better reading of the *visible* boundary can proceed on the public masks. Freeze a new plan first.

## Counts and limits

- 224 [screened records](SOURCES.md) include 102 retained, 81 pending and 41 excluded. There are 96 cards and 275 [verified ledger rows](CLAIMS.md). [Library metadata](reviews/ref-check.md) gave 91/99 automatic matches. Seven mismatches are standards, theses, guides or a publication year. One DOI (zhao2020specific) has no Crossref record, as in the earlier check. None of these is new. All 36 sources cited in Version 8 are in the library.
- 37 hypotheses and 41 registered attempts. The 29 December run adds one of each. The later [14 computational studies](../v3/RESULTS_SUMMARY.md) are a separate archive. No active experiment or queue claim in this session.
- The [venue list](../docs/venues.md) records 31 March 2027 for the Machines special issue, 92 days from this handoff. The team has not selected a venue. Desktop token count UNKNOWN.
