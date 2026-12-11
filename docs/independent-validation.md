# Independent validation of research attempts

Use the five-file record below for each new prospective attempt in `experiments/<hypothesis-id>/runs/<run-id>/`. It preserves the approved test, the observations and the review of what those observations support. Ground the attempt in the [research workflow](research-workflow.md), the relevant [claims ledger](../knowledge/CLAIMS.md) evidence and the [current turning comparison](project-scope.md).

## 1. Freeze the design

1. The proposer writes `plan.json`. Alongside the ordinary plan fields, record `proposed_by`, `method_basis`, `literature`, `resources` and `criterion`. State the decision the test can change and its evidence level, such as numerical screen, apparatus check or main physical evaluation. Use verified claim IDs in `literature`. A self-contained arithmetic or synthetic check may use an empty list with a stated method basis.
2. A reviewer different from the proposer examines the frozen design. In `design-review.json`, record `reviewer`, `mode` (`manual` or `independent-loop`), `status` (`approved` or `revise`), `plan_sha256`, `method`, `evidence` (list of shared repo-relative paths) and `checks` (written findings under `problem`, `method`, `criteria` and `resources`). Use the fingerprint command below to bind the review to the exact plan content. Record what the reviewer inspected and how they challenged it. A manual review can be performed by an eligible independent person. An independent-loop review uses a distinct reviewer who works from the files, checks the rationale and records their own conclusion.
3. Resolve requests to revise before executing. Recheck and refingerprint any changed plan. Commit `plan.json` and the approved `design-review.json` before the run. They may enter in one commit. Keep results and the report out of the design snapshot. Keep any required lab approval or private-data access reference in the plan. When approval is pending, leave the attempt on hold at the design stage and describe the dependency in the handoff.
4. From the repo root run preflight with the repo-relative plan path. It checks the approved design against the committed files and prints the full current commit SHA to record as `design_commit`. Execute the frozen command or protocol after preflight.

```text
python scripts/research.py fingerprint experiments/<id>/runs/<run-id>/plan.json
python scripts/research.py preflight experiments/<id>/runs/<run-id>/plan.json
```

The design reviewer names the most credible rival explanation and checks whether the comparator can distinguish it. Check the independent unit, valid measurement range, exclusions, data leakage, practical threshold and whether the available sample could resolve it. Match the review effort to the test. A narrow screen may need only a calculation check or source comparison. A main evaluation needs the frozen cohort split, a measurable operating envelope and the physical gates in the [study decision register](study-gates.md#turning-decision-register).

For new runs that use shared scripts, configurations or fixtures, commit those files before design review and add `execution_snapshot` to the plan. Set `commit` to the full SHA of that revision and `paths` to a list of the exact Git paths for the executable code and relevant shared inputs. Preflight verifies that the listed files agree with the approved revision in both the design commit and the working tree. A committed change puts that plan on hold. Use a checkout with the reviewed files, or freeze a revised attempt. Existing plans and tests that have no shared execution files can omit the snapshot.

Record private inputs via local identifiers and versions that an authorized reviewer can inspect. Keep private files, identifiers and licence keys out of shared path lists. Document deviations in the result, and use a new attempt for changes to the comparator, analysis or decision criteria that could change the result.

### Criteria and resources in the plan

| Field | What to freeze |
|---|---|
| Numeric `criterion` | Use `{"type":"numeric","metric":"…","unit":"…","direction":"higher","positive":…,"negative":…}` with finite thresholds. For `higher`, the positive threshold is above the negative threshold. For `lower`, it is below. Choose a practical gap for inconclusive evidence and state how bounds will be calculated using the independent units. |
| Qualitative `criterion` | Use `{"type":"rubric"}` and write observable conditions for positive, negative and inconclusive decisions in the plan. Identify the evidence and the validity checks. Suitable for a literature comparison or engineering decision where a single numeric metric would misrepresent the question. |
| `resources` | Give nonempty written entries under `software`, `access`, `compute` and `implementation`. Plan relevant software and versions, local permission or licence availability, stock/instrument/data access, projected CPU/GPU/memory/storage or machine time, and the amount of new or reused code and dependencies. State unknowns that could block execution. |

For example, a paired prediction gain could be `MAE_A - MAE_B` in mm on common held-out observations, with larger values preferable. Select the positive and negative thresholds before seeing results. The space between thresholds and intervals that cross a threshold remain inconclusive. A failed matching or metrology check calls for an invalid result, even if the error estimate looks promising.

## 2. Commit the provisional result

Write `result.json` and `REPORT.md` after execution. Add `executor`, preflight's full `design_commit` and `resources_used` to the ordinary result fields. In `resources_used`, record actual `software`, `access`, `compute` and `implementation`. Explain any difference from the approved resources in the report. Record actual versions, command or run steps, code paths and dependency changes, machine or compute use, and scope-relevant limitations. Identify material or software access through approved references or neutral descriptions. Keep licence keys, machine identifiers that the team treats as sensitive, and private raw or derived files local. Cite at least one shared evidence path in each review.

Report the independent sample count, comparable observations, exclusions, metric units and uncertainty. Identify which files or source locations can be checked. A literature assessment reports source process, setting, access and checked passage. A simulation or synthetic control identifies its assumptions and simulated quantities. Carry forward the tested evidence level when describing either. A large new implementation or a licensed CAD/FE package needs an explicit purpose, reproducible inputs or a local inspection method, versioned settings and feasible resource access.

Commit `result.json` and `REPORT.md` as the provisional snapshot, with the design commit in its history and all paths listed in `artifacts` present in the snapshot. Record this as `result_commit`. The reviewer uses the artifact revisions from that commit. A new reviewer reproducer can enter with the review. Preserve deviations, unresolved cases and negative findings in the record.

## 3. Review before promotion

The result reviewer is distinct from the proposer and executor. The independent design reviewer can also review the result if they did neither of those jobs. Bind `result-review.json` to the provisional result using `result_sha256` (from the fingerprint command) and the full `result_commit`. Include `reviewer`, `mode`, `status` (`approved`, `revise` or `inconclusive`), `conclusion`, `method`, `next_action`, `evidence` (shared repo-relative paths) and written `checks` under `provenance`, `reproduction`, `criteria` and `limitations`. Describe exactly what was rerun or inspected. Use a documented local check where licensing or privacy constrains reproduction.

```text
python scripts/research.py fingerprint experiments/<id>/runs/<run-id>/result.json
python scripts/research.py check
```

- Confirm the plan and baseline revision, the independent units, the shared scored subset and the planned decision criteria. Verify which data informed tuning, compare exclusions and realized coverage across cohorts, and test whether one group drives the headline result. For a small dataset, audit every insert ID and recompute the per-insert comparison from eligible observations.
- For approval of a directional numeric result, include `interval` with `lower`, `upper` and `basis`. The entire bound must meet the relevant frozen threshold. Explain whether it describes computation, sensitivity or sampling uncertainty, how it was computed and the claim it supports. Whole-insert predictive error, measurement repeatability and numerical agreement answer distinct questions. Overlapping cross-validation fits can make naïve intervals too narrow. [Cross-validation evidence](https://pmc.ncbi.nlm.nih.gov/articles/PMC11412612/)
- Keep a valid negative result if its bounds support the frozen negative region. If the observations cannot resolve a meaningful effect, use an inconclusive review and name the measurement or independent replication that would resolve it. A validity failure needs a correction before drawing a directional conclusion.
- For a rubric, map evidence to each frozen condition and explain unresolved alternatives. Check source provenance and scope before any claim can enter the ledger or manuscript.
- Distinguish rerunning the same inputs, independently recomputing the same inputs and replicating the result on fresh independent data. Report which occurred. Commit the review before the queue promotes the conclusion and reviewer’s next action. A revise or inconclusive review retains the provisional record and names a dependency or bounded follow-up. [National Academies definitions](https://www.ncbi.nlm.nih.gov/books/NBK547546/)

## Record boundaries

The local check and CI validate the structure, fingerprints, matching snapshots and commit ancestry. Use those checks to catch missing, changed or misordered records. Independent reviewers still check what ran, evidence quality, reviewer roles and the scope of conclusions. Follow the team's existing approval and [claim verification workflow](../.agents/skills/verify-claims/SKILL.md) for publication use.

CI runs repository validation and offline tooling tests on shared files. Run licensed programs, private analysis and machine experiments only in their authorized settings. Share eligible code and sanitized evidence under the [local-data rules](../data/README.md).

The three previously migrated Vicomtech and ExtraDrey attempts retain their historical three-file records and remain visible. The five-file protocol applies to new prospective attempts. Consult each historical report for provenance and open limitations.
