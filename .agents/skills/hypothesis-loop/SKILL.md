---
name: hypothesis-loop
description: Plan, test, or resume a mechanical hypothesis for the CNC turning tool-wear project. Use for a proposed mechanism, an exploratory calculation, simulation, public-data test, or lab experiment that needs a falsifier and a recorded decision.
---

# Mechanical hypothesis loop

1. From the repository root, read `AGENTS.md`, `knowledge/STATE.md`, and the last three entries of `knowledge/LOG.md`. Read [the workflow](../../../docs/research-workflow.md) and [the topic map](../../../knowledge/MECHANICAL-TOPICS.md), then run `python scripts/research.py status`. Resume an existing hypothesis if one covers the question.
2. Use [textbook and literature discovery](../../../docs/topic-discovery.md) and the [study gates](../../../docs/study-gates.md) to choose the next decision. Under `experiments/<hypothesis-id>/runs/<YYYY-MM-DD-NN-slug>/`, draft `plan.json` with a falsifier, control, practical thresholds, evidence, shared execution snapshot and expected resources. Follow the [independent validation protocol](../../../docs/independent-validation.md) for all stages.
3. Commit an independently approved `design-review.json` and its plan before executing. Run `python scripts/research.py preflight <repo-relative-plan-path>`. Execute the frozen test, then commit `result.json` and `REPORT.md` with the run provenance, actual resources and limitations.
4. Independently review the committed result and artifacts, then commit `result-review.json`. Promote an advance or drop decision only after approval. For inconclusive and invalid work, name what would resolve the uncertainty or failure. Retain every attempt and use a new folder for a materially revised test.
5. Keep private experimental data local. Obtain human sign-off for scientific decisions and physical runs. Delegated workers return their assigned attempt artifacts. The top-level agent integrates shared records, runs `python scripts/research.py check` and completes the session handoff.
