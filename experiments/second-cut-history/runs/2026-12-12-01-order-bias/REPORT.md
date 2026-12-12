# Balanced order can hide a difference between the two speed transitions

## Scope and provenance

**Synthetic design check.** Can a paired comparison clear an adoption margin that a single probe would miss? Freeze the six hypothetical first-position absolute errors in the [plan](plan.json). Both speed alternatives are known only in this illustration. Units are µm of absolute prediction error. The margin of 5 µm is illustrative.

## Method and quality checks

Preflight gave `cf0f0d55b592fad12ffe83028e549c1cb02e5354`. Run `python scripts/probe_order.py` in Python 3.12.10. The [calculation](../../../../scripts/probe_order.py) used exact fractions and took 0.36 s. No deviations. For three consecutive two-visit blocks, independently assign one AB and one BA in either order. Enumerate all eight schedules and 108 sets of penalties, 864 combinations in total.

Let A and B denote the settings and G the average error of A minus the average error of B if used first. The second observation adds a common penalty p plus u after A or v after B. In AB the additional loss on B reduces the apparent gain by p + u. In BA the loss on A increases it by p + v. With equal counts the observed paired gain becomes

$$G_{\mathrm{pair}} = G + (v-u)/2.$$

The script checks this identity and the randomization average of the first-only contrast for every penalty setting. First-only compares three A-first errors with three B-first errors from different visits.

## Results

The single-probe gain was 2.5 µm. All 18 equal-penalty settings conserved that gain. **18 of 108** settings met the 5 µm paired margin despite a below-margin single-probe gain. For example, u = 0 and v = 8 give 6.5 µm in the paired analysis at any tested common penalty.

The first-only contrast averaged 2.5 µm across randomized schedules, ranging from −1 to 6 µm. Two of the eight schedules reached the illustrative margin. Each ordered pair of visits had one AB and one BA. No visits were lost. [Exact first-position values and all settings](order-grid.json)

## Decision and next action

**Positive · advance the design control.** The counterexample rules out relying on order balance alone for a single-probe interpretation under this loss model. The counts are scenario counts, with no empirical probabilities. Different thermal histories, changed geometry or speed settling remain possible physical mechanisms to test.

Keep the paired question. Also preassign order within exposure blocks on each insert, log first-land assignment separately, and report a first-position-only analysis with its own coverage. State whether models were fitted on first-position data or whether this is a sensitivity of frozen fits. An inconclusive first-only result leaves a standalone deployment claim unresolved. Earlier pairs may change subsequent wear histories. A full single-probe policy would require separately assigned insert trajectories.
