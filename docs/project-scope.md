# Bachelor’s project scope

**Revised 21 December 2026 for supervisor approval.** The [LaTeX proposal](research-proposal.tex) and [compiled PDF](research-proposal.pdf) are the current design. The team records an approved research question in [the research brief](research-brief.md).

The [pilot worksheet](pilot-protocol.md) specifies kinematic matching, thermal and vibration controls, optical repeatability checks and the data fields for testing them.

The [secondary learning question](../knowledge/reviews/paired-mechanics.md) uses the planned paired training cuts to test one production-speed trace at prediction time. It leaves the primary comparison and insert allocation unchanged. Modal interpretation and physical work depend on pilot checks and approval.

## Recommended study

**For a planned diagnostic cut, does a common observation speed improve flank-wear estimation enough to justify the switch from production speed?** The wear target is mean VB (mm) measured with calibrated optics. At each visit, make two otherwise matched short cuts on the same worn insert, one at production speed and one at the common reference speed. Randomize AB and BA once each per adjacent two-visit block on each edge. Use a pre-pair optical label from [all fixed stations](pilot-protocol.md#read-a-fixed-zone-under-blind-ids). Preserve partial profiles and reasons for exclusion. The [supervisor decision sheet](measurement-decision.md) separates this paired comparison, a first-position check and the cost of adding an extra cut to passive monitoring. Match the reference diameter across visits where feasible and verify actual rotation. The [geometry check](pilot-protocol.md#check-the-geometry-across-visits-before-allocating-stock) connects the stock layout to the intended vibration features. Run the same-speed pair on inserts accumulating wear at the middle speed to assess ordinary repeat and order differences.

Propose one material lot, one insert grade and geometry, one coolant regime, one accelerometer and nine independent inserts across three production speeds. Keep one or two pilot inserts separate. The main comparison holds out all inserts from the low speed and then the high speed. Match scored checkpoints, feature sets and model capacity, and include a cutting-time/setting baseline. Freeze the practical gain and burden limits after the pilot and before main runs.

## What the same trial can answer

The [campaign worksheet](turning-campaign.md#fewer-readings-and-fewer-stops-are-separate-decisions) separates the time spent reading images from stopping the lathe. A reduction in manual reading can be tested offline. Removing a stop changes the heat history and needs its own comparison. Keep every test measurement and ask whether fitting on fewer measured training widths changes the choice of observation speed. If synchronized current or force is available, compare channels on identical visits and report [coverage and vibration fallback](turning-campaign.md#how-to-judge-an-extra-sensor) separately. These analyses cannot replace the primary outcome.

The [mechanical and statistical tests](turning-campaign.md#which-ideas-from-the-alternative-transfer) investigate production order, which force drives a wear model and how many independent calibration inserts an interval needs. They start with calculations. Additional speed histories and calibration stock need separate justification and approval.

## Why the design changed

The earlier proposal compared ordinary cutting vibration with a dedicated test cut. The revised control matches the second acquisition and workpiece geometry. Koren et al. experimentally changed depth of cut in turning (C17), and Kisel et al. describe a turning test cut for chip-based wear-intensity estimation (C18). The literature supports arguing for the **specific order-balanced VB comparison and cost trade-off** as the contribution. The [research record](../knowledge/reviews/proposal-research.md) gives the evidence, hypotheses, and limits.

## Lab meeting

Approve or revise the lathe, stock, inserts, sensor, optical reference, availability of machine hours and stop criteria. Use the pilot to check the observable wear range, repeatability, probe-induced wear and speed-change burden. CAD can document fixtures. Reserve ANSYS or a measured impact response for a specific mounting or resonance question.

If the pilot supports just two speeds, treat cross-speed transfer as exploratory and prioritize replicated whole-insert holdout. If neither lab design is practical, consider optical measurement agreement (see [Lazar et al.](../knowledge/cards/lazar2024registration.md)).
