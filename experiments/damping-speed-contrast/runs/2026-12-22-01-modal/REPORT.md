# Why the first damping check stopped

## Scope and provenance

The [reviewed plan](plan.json) asks whether a delay correction reduces bias in simulated turning spectra. The [code](modal.py) at `4d2cf2bbf8dee6f709d0ef215f5787b7bb577df3` ran once after preflight at `92cf3f13148d7ebe6f7b73577952f9e97706c3d8`. [Command and failure](failure.txt). CPython 3.12.10 and NumPy 2.5.2 on CPU. Elapsed time and peak memory are UNKNOWN. No measured signals or private records.

## Method and quality checks

The design pairs five visits on each of 15 constructed inserts. For each trace the solver intersects the damping ranges allowed by every frequency bin. It samples the nominal delay and two endpoints to find feasible witnesses. A separate inequality covers the continuous delay interval.

Line 137 tests true damping containment inside the sampled set at **every** delay tolerance. With a relative delay error of +0.01%, a true delay of 1.0001 times the reading lies in the primary three-point set. The wider ±0.1% check samples 0.999, 1 and 1.001 times the reading. Those three points omit 1.0001. The actual damping can therefore be outside this sampled set even if the continuous interval contains it. The [design](design-review.json) requires containment for primary witnesses. It makes no guarantee at three arbitrary points in the wider interval.

## Results

**Invalid.** The assertion failed before any table was written. No slope, sign, error or coverage result is available. The traceback does not identify which trace or tolerance failed, so the specific trigger remains UNKNOWN. The inconsistency between the guard and the design follows from code inspection. No frozen file changed.

## Decision and next action

Retest in a new folder after independent review and preflight. For traces from the single-mode model, check true damping against the outer bounds at every tolerance. Require containment in sampled witnesses at the primary delay tolerance. Keep every other control and the decision rule. Recheck the actual failure if any assertion still fails.
