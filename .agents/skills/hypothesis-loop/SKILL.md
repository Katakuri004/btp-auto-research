---
name: hypothesis-loop
description: Plan, test, or resume a mechanical hypothesis for the CNC turning tool-wear project. Use for a proposed mechanism, an exploratory calculation, simulation, public-data test, or lab experiment that needs a falsifier and a recorded decision.
---

# Mechanical hypothesis loop

1. From the repository root, read `AGENTS.md`, `knowledge/STATE.md`, and the last three entries of `knowledge/LOG.md`. Read [the workflow](../../../docs/research-workflow.md) and [the topic map](../../../knowledge/MECHANICAL-TOPICS.md), then run `python scripts/research.py status`. Resume an existing hypothesis if one covers the question.
2. Select a topic and check the sources before planning a test. Use a unique `experiments/<hypothesis-id>/` with `hypothesis.json` as the handoff record. Under `runs/<YYYY-MM-DD-NN-slug>/`, freeze `plan.json` before seeing test results. Specify the prediction, falsifier, matched baseline, metric, minimum useful effect with units, and quality checks. Identify what stays matched and what changes between arms.
3. Record the canonical plan hash from `python scripts/research.py fingerprint <repo-relative-plan-path>` in `result.json`. Keep `REPORT.md` alongside it. Record reproducible commands and provenance, the observed effect and its limits, and whether the evidence is calculated, simulated, or measured. Use the workflow's schemas and report headings.
4. Record the outcome (`positive`, `negative`, `inconclusive`, `invalid` or `blocked`) and the decision (`advance`, `retest`, `drop` or `blocked`). State how the evidence compares with the threshold and what happens next. Retain every attempt with its reasons, using a new folder for a revised test.
5. Keep private experimental data local. Obtain human sign-off for scientific decisions and physical runs. Delegated workers return their assigned attempt artifacts. The top-level agent integrates shared records, runs `python scripts/research.py check` and completes the session handoff.
