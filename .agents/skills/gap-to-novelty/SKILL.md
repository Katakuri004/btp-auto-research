---
name: gap-to-novelty
description: Turn the evidence matrix and taxonomy into concrete, defensible research gaps and a novel contribution for a publishable tool wear study. Use this whenever the user asks about research gaps, novelty, "what can we contribute", choosing a research direction, a hypothesis, positioning against prior work, or reviewer-style "is this novel enough", and before committing to an experiment plan.
---

# From gaps to a novel contribution

Assess a candidate contribution against the strongest available prior art and the test the team can run. Treat novelty as scoped to the screened evidence.

## Procedure
1. **Candidate gaps** from `knowledge/reviews/taxonomy.md` and `evidence-matrix.md`: sparse cells, recurring author-stated limitations, recurring weaknesses we flagged (leakage, single condition, no uncertainty, no open data).
2. **Challenge the gap.** Log targeted searches for the same intervention, comparator and outcome. Use the closest studies to narrow the claim. Move a covered idea to the control list if it still improves the experiment.
3. **Screen feasibility.** Identify the limiting resource, achievable independent sample, useful outcome and least expensive differentiating test. Mark a lab-dependent idea conditional if access remains uncertain. Use the [study gates](../../../docs/study-gates.md).
4. **Write the contribution.** State the mechanism, comparison, outcome and validation scope. Explain what either a credible positive or a precise negative result would add. Compare with the closest verified work. Reserve priority claims for evidence that supports that breadth.
5. **Register a falsifier.** Choose a practical margin in the outcome's units and a plausible control. Record study candidates, supporting controls and fallbacks in `knowledge/reviews/novelty.md` or a linked dated screen. Log consequential choices in `DECISIONS.md`. Desk design can proceed provisionally. The team owns the final research question and physical approval.

## Candidate directions worth testing against the literature (not claims; verify)
- Cross-condition / cross-material generalisation in turning (held-out cutting conditions, transfer learning, domain adaptation)
- Low-cost sensing: controller spindle current/power or MEMS accelerometers vs dynamometer
- Physics-informed or hybrid models combining wear laws (Taylor tool life, Usui/Archard-type wear rates) with data
- Calibrated uncertainty for VB / RUL and its use in tool-change decisions
- Small-data regimes (few tools per condition) with data augmentation or simulation-informed priors
- An openly released turning dataset with rigorous protocol (a contribution in its own right)

## Reviewer simulation
Write the 5 hardest questions a reviewer at the target venue would ask and how the plan answers them.
