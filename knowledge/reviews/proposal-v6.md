# Review of the DTU proposal and the short preprint

28 December 2026 · [Report](../../output/pdf/CNC-TURNING-PROPOSAL-V6.pdf) · [Editable files](../../output/pdf/CNC-TURNING-PROPOSAL-V6-SOURCE.zip) · [Six-page preprint](../../output/pdf/CNC-TURNING-PROPOSAL-V5.pdf) · [Reproduction guide](../../docs/bachelors-proposal-v6/replication/README.md)

## Choice of format

The user supplied a 61-page mechanical engineering report and confirmed Delhi Technological University. Its topic, names, acceptance claim and scientific content were excluded. The source document was read locally and is not included in either package. The draft uses short technical paragraphs, 12-point serif body, an unsigned declaration and one finding and design implication per principal study. The acknowledgement includes a tools disclosure for the group's review.

| Element | Supplied example | This proposal |
|---|---:|---:|
| Opening pages including cover, abstract, contents, lists and symbols | 9 | 9 |
| Introduction | 2 | 2 |
| Literature review | 8 | 8 |
| Synthesis, gaps and objectives | 3 | 3 |
| Methods | 11 | 14 |
| Results and discussion | 20 | 11 |
| Conclusions and limitations | 3 | 2 |
| Appendices | 1 | 3 |
| References and data sources | 4 | 4 |
| Total pages | 61 | 56 |

The reference describes a completed simulation study. The present project has no treated laboratory pairs. Chapter 7 reports the available evidence, with the 16-week schedule in Chapter 6. The separate two-column edition answers the four preprint review screenshots. All earlier versions remain in their original locations.

## Response to the preprint review

| Concern | Change and evidence |
|---|---|
| Abstract, motivation, aim | Pilot and outputs lead the abstract. Chapter 1 relates finish and force to wear and distinguishes regular mean and irregular maximum criteria. C27, C159–160, C200–201, C241. |
| Literature and closest comparisons | Short edition adds nine sources and drops Riley. Chapter edition adds six more. C26, C34, C63–72, C181–182, C196–203, C209–211, C213, C216–219, C227–230, C242–243. Bertolini is a precedent for terminal remeasurement. The clearer-worn control is essential to this proposal. Bushlya is used only for the abstract-level material mechanism. |
| Gap | Chapter 4 names all six screened resources, limits claims to inspected files and separates milling and mixed processes. C235. |
| Hypothesis and objectives | Chapters 5–6 compare mean absolute changes on worn deposits and controls. A usable pair is a subset of comparable pairs. Enrolled failures stay in the denominator. The thresholds are design choices subject to approval. |
| Physical feasibility | One corner per insert, two groups of ten plus four fresh controls. Screen at most 40 worn inserts. Confirm material, grade, budget, bookings and safety before collection. No cap on pilot spending has been authorised by this draft. |
| Analysis | No classifier, marking-effort estimate, unexplained segmentation result or unconditional novelty claim. Methods distinguish individual uncertainty, control equivalence and between-group intervals. C223–224, C231–232, C244–245. |
| Reproducibility | 12 figures, 24 tables, 31 cited entries, 10 data or code links/records. Each source release includes the plotted inputs, checking script and a blank remount sheet. Public image archives are obtained from ExtraDrey. Keep completed lab records local. |
| Decision | Chapter 8 prioritises damage and qualification, then recovery and controls. A positive contrast is not a condition for continuing. |

## Repeat analysis of public images

Analysis base [50491a1](https://github.com/Katakuri004/btp-auto-research/tree/50491a1629ae5acc779dc3a378a24e069f17e356/v3/experiments/e04_registration). Compared with the inputs to [report.py](../../docs/bachelors-proposal-v6/replication/report.py). The new [repeat file](../../docs/bachelors-proposal-v6/replication/recheck.json) uses the same algorithms as the archived computation. This is a reproducibility check, not an independent physical experiment.

Three public tar files passed the recorded SHA-256 checks. A CPU run decoded 104 images. Windows, Python 3.12.10, NumPy 2.5.5, OpenCV 5.1.0, one OpenCV thread, seed 17 for matching. The first partial repeat stopped when one disagreement was found. The full repeat retained all decisions. No parameters were tuned.

| Masked comparison | Archive | Local repeat |
|---|---:|---:|
| First view to later views at 150× | 7/49 | 6/49 |
| First view to later views at 100× | 12/49 | 11/49 |
| Consecutive high magnification | 48/49 | 48/49 |
| Same visit across magnifications | 52/52 | 52/52 |

[check_spans.py](../../docs/bachelors-proposal-v6/replication/check_spans.py) measured the two local failures. CT018_1 at 90 s FF had 56 positions spanning 464 by 422 px. At 180 s FFL there were 65 spanning 519 by 603 px. Both horizontal spans were short of 600 px. The software-level cause is unknown. In a separate negative control the unmasked CT017_1 / CT019_1 comparison at 150 s FF passed locally. The annotated strip contained 98.2% of raw inliers. The interior-only comparison failed as desired on all six wrong-edge pairs in both runs. See C246–248.

The figure inputs preserve the archive results, separately labelled. The missing-candidate test and Monte Carlo simulation are archival, not new reruns. The geometric and planning arithmetic was recalculated. See C249–252. The treatment, mounting and laboratory controls are planned only.

## Checks before handoff

- [Registry checks](ref-check.md) cover 88 entries. All 31 report keys appear in the master bibliography and verified ledger, including the 25 in the shorter paper. The two remaining metadata issues unrelated to these documents were not imported.
- Both source packages extracted and compiled in independent clean temporary folders. All file contents matched the packaged sources. Both builds produced identical extracted layout text and rendered pages to their published local counterparts, checked at 935 px for the report and 960 px for the preprint. No final LaTeX box warnings, missing glyphs or unresolved citations.
- Three synthetic tests for the remount worksheet passed for each edition, including a far-end alignment failure, threshold equality, missing values and duplicates. Script success verifies the arithmetic only.
- Group members should review the scientific choices and declaration before signing. The identified PDFs and source ZIPs are local. No GitHub publication was requested for these revisions.
