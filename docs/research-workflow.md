# Mechanical hypothesis workflow

## Choose and test one candidate

1. Read [AGENTS.md](../AGENTS.md), [STATE](../knowledge/STATE.md) and the last three [LOG](../knowledge/LOG.md) entries. Run `python scripts/research.py status`. Resume planned work if ready, otherwise take the highest-priority ready item that fits the request. Leave unavailable hardware, data or approvals on hold.
2. Use the [paired turning baseline](project-scope.md). Rotate through the [mechanical topic map](../knowledge/MECHANICAL-TOPICS.md) and dated [search log](../knowledge/search-log.md). Identify a mechanism, observable, competing explanation, and project decision the evidence could change. Search for disconfirming evidence and comparable prior art. Log process, query, source, access and decision.
3. Use the cheapest check that can change the decision. Progress from dimensional or analytic checks through synthetic controls, comparable public data, and approved bench or lathe tests as appropriate. Use separate attempts when stages test different predictions. A calculation or synthetic result can justify a measurement or reject an assumption. A physical wear claim requires physical evidence.

Run `python scripts/research.py coverage` to see registered candidates by topic. The search log records which lanes have actually been searched. Treat lane rotation as coverage of a finite topic map, with new mechanisms added as they emerge.

## One candidate and three files per attempt

Create `experiments/<hypothesis-id>/hypothesis.json`, using a lower-case hyphenated slug. Put each attempt in `runs/<YYYY-MM-DD-NN-slug>/`, with a two-digit sequence unique within that day and hypothesis. A queued hypothesis can have no runs. A planned run can contain only `plan.json`. Complete attempts have three required files. Link scripts and small shareable artifacts from the record.

| File | Required content |
|---|---|
| `hypothesis.json` | `id` matching the folder, `title`, map ID as `topic`, `prediction`, `mechanism`, repo-relative `baseline`, integer `priority` with 1 highest, boolean `ready`, and `next_action`. The latest attempt supersedes initial readiness and next action. |
| `plan.json` | `hypothesis_id`, `run_id`, `origin` as `prospective` or `historical`, and `mode` as `literature`, `analytic`, `synthetic`, `public-data`, `private-analysis` or `physical`. Include `data_access` as `public`, `synthetic`, `local-private` or `none`; `input_provenance`; `command` or reproducible physical protocol; relevant comparison and base revision in `baseline`; `comparator`; `independent_unit`; `metric` with units; `positive_if`; `negative_if`; and `validity_checks`. Private and physical plans require an `approval` reference or the value `pending`. |
| `result.json` | `plan_sha256`, `outcome`, `decision`, `summary`, `limitations`, boolean `ready`, `next_action`, and lists `artifacts`, `claims`, `metrics` and `usage`. Artifacts are existing shared files. Claims are verified ledger IDs. Metrics use `name`, finite numeric `value`, and `unit`. Positive and negative results need a traceable artifact or claim. |
| `REPORT.md` | A title and four second-level headings in order, each with content. **Scope and provenance**, **Method and quality checks**, **Results**, **Decision and next action**. Use lower headings inside sections. Explain what ran, input revisions, setup and software, command/seed, findings, limitations and deviations. |

See the migrated [negative coverage test](../experiments/extradrey-cross-speed-coverage/runs/2026-12-11-01-coverage/REPORT.md) and [exposure baseline](../experiments/extradrey-exposure-baseline/runs/2026-12-11-01-time-only/REPORT.md) for examples. Their plans are marked historical. For new prospective work, commit the plan before inspecting results. Record the plan commit if work was delegated. The fingerprint verifies plan contents across Git line endings and JSON formatting, while plan history establishes when it was frozen.

```text
python scripts/research.py fingerprint experiments/<id>/runs/<run-id>/plan.json
```

Predefine the direction, comparison, practical margin and invalidation criteria before inspecting outcomes. State what changes and what is matched. Hold out independent inserts or whole speed cohorts where the claim requires it. Score the same valid observations across comparators and report attrition by group. For a physical pair, retain both observations and a calibrated optical label. Track actual order and metrology repeatability. A revised test gets a new attempt. Preserve earlier plans and results.

## Decide from the evidence

| Outcome | Allowed decision | Meaning |
|---|---|---|
| `positive` | `advance` or `retest` | The prespecified criterion was met. Advance within the tested evidence level. |
| `negative` | `drop` or `retest` | The planned falsifier was observed under usable conditions. Archive the candidate in the queue or retest a specific design issue. |
| `inconclusive` | `retest` or `blocked` | Precision, controls or coverage cannot resolve a meaningful effect. |
| `invalid` | `retest` or `blocked` | A validity condition failed. Preserve the failure and propose a correction. |
| `blocked` | `blocked` | A prerequisite prevents the test. Record what unblocks it. |

Retain negative and invalid attempts as evidence for future agents. Scientific approval stays with the team. A queue decision records the next research action.

## Parallel work and handoff

The integrator assigns an exclusive hypothesis or run path and supplies a clean base commit. Use separate branches or worktrees for independent contributors. Workers return their branch, changed paths, rerun command and blockers. They leave shared README, STATE, LOG and evidence ledgers to the integrator. Reserve run sequence numbers before delegating within one hypothesis. The integrator reviews overlap, folds verified evidence into the shared ledgers, checks the repository and records any unmerged branches by base and head commit.

Run `python scripts/research.py check`. Use [session-handoff](../.agents/skills/session-handoff/SKILL.md) to update state, session log and decisions. Commit the sanitized deliverables. A new agent can resume from a clone without the original host chat. Review staged paths and content for private artifacts and personal or machine details before sharing.

## Token accounting

Each `usage` entry has a `stage` (`scan`, `plan`, `test`, `review` or `whole-turn`), `source` and available counts under `input_tokens`, `output_tokens`, `cached_input_tokens` and `reasoning_output_tokens`. Leave unobserved counts as `null` and use source `unavailable` where appropriate. Record a multi-stage turn once as `whole-turn`. Cached input and reasoning output are subtotals. Record CLI version and accounting scope, especially when agents share one enclosing turn. Run `python scripts/research.py tokens` to inspect the recorded rows.

Optional Codex CLI collection uses one fresh invocation per named stage. Filter the single completion event in memory. Use public-only prompts where the CLI can call external services. The helper prints only selected scalars, rejects streams containing multiple completed turns, and reports null if no usage was emitted. Keep any retained raw events local and outside the repository. [Codex JSONL event documentation](https://learn.chatgpt.com/docs/non-interactive-mode#make-output-machine-readable)

```powershell
$researchCodex = (Get-Command codex.exe -ErrorAction Stop).Source
& $researchCodex exec --json --ephemeral "Read AGENTS.md. Perform only the named public-source scan. Report its result." |
    py -3.12 scripts/research.py usage --stage scan
```
