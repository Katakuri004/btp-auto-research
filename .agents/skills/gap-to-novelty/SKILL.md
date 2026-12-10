---
name: gap-to-novelty
description: Turn the evidence matrix and taxonomy into concrete, defensible research gaps and a novel contribution for a publishable tool wear study. Use this whenever the user asks about research gaps, novelty, "what can we contribute", choosing a research direction, a hypothesis, positioning against prior work, or reviewer-style "is this novel enough", and before committing to an experiment plan.
---

# From gaps to a novel contribution

A gap is only real if a targeted search fails to fill it. A contribution is only publishable if it is testable with resources we actually have.

## Procedure
1. **Candidate gaps** from `knowledge/reviews/taxonomy.md` and `evidence-matrix.md`: sparse cells, recurring author-stated limitations, recurring weaknesses we flagged (leakage, single condition, no uncertainty, no open data).
2. **Kill test** each gap: run 2-3 targeted searches (`$lit-search`, logged) designed to find papers that already fill it. Record the result. Survivors only move on.
3. **Feasibility** score each survivor (1-5) on: our machine/sensors/materials, data volume obtainable in the time left before the target deadline in `docs/venues.md`, compute, team skills, novelty strength, fit to target venue.
4. **Contribution statement** for the top 1-2: "We are the first / among few to ___ for turning of ___, showing ___, evaluated by ___ against ___ baselines." Then list the 3 closest prior papers and state precisely how we differ.
5. **Hypotheses** in falsifiable form with the metric and the comparison (e.g. "A physics-informed loss reduces leave-one-condition-out RMSE of VB by ≥15% vs the same network without it").
6. Write `knowledge/reviews/novelty.md` and a dated entry in `DECISIONS.md`. Stop and ask the humans to choose before `$experiment-design`.

## Candidate directions worth testing against the literature (not claims; verify)
- Cross-condition / cross-material generalisation in turning (held-out cutting conditions, transfer learning, domain adaptation)
- Low-cost sensing: controller spindle current/power or MEMS accelerometers vs dynamometer
- Physics-informed or hybrid models combining wear laws (Taylor tool life, Usui/Archard-type wear rates) with data
- Calibrated uncertainty for VB / RUL and its use in tool-change decisions
- Small-data regimes (few tools per condition) with data augmentation or simulation-informed priors
- An openly released turning dataset with rigorous protocol (a contribution in its own right)

## Reviewer simulation
Write the 5 hardest questions a reviewer at the target venue would ask and how the plan answers them.
