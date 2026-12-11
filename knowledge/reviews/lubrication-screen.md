# Lubrication and coolant delivery screen

**11 December 2026 · M05, M07, M08 and M09 · exploratory literature screen**

Bhandari's machine-design contents point to bearing lubrication, film regimes, lubricant viscosity and temperature as mechanisms to consider. These leads motivate recording machine warm-up and idle behavior. Coolant delivered to the cut is a separate variable, with possible changes in heat transfer, friction and background vibration. [Chapter locators](book-chapter-mechanics.md)

## What could still be tested

Jouini et al. compared dry and minimum-quantity lubrication (MQL) during hard turning of AISI 4340 with coated cermet inserts. They measured flank wear optically and tracked chip temperature and wear morphology in the tested conditions (C31). A broad dry-versus-MQL tool-wear comparison has direct prior art. Its findings are specific to the tested material pair and operating range. [Publisher full text, sections 2–3](https://www.mdpi.com/2227-9717/14/9/1378)

For this project, ask whether the approved coolant delivery adds **enough no-contact vibration to bias the feature used in the matched reference pass**. The early search did not establish how common this exact control is. Treat it as a measurement check. A separate contribution would need a replicated effect large enough to matter for reference-pass performance, and a closer prior-art search on measurement uncertainty and pump interference.

## Lowest-cost discriminator

1. Confirm whether the lab's planned cut uses coolant, what operating states the supervisor allows, and whether independent RPM and vibration can be acquired with the planned mount. With one fixed state or no coolant available, keep the state as a logged control in the primary pilot.
2. If two existing idle states are approved, plan a guarded no-contact comparison at the same measured RPM, same axis positions/mount and similar warm-up. Alternate order across synchronized capture blocks. Include repeat pairs within the same state. Save state, timing, available flow/pressure information and feature bandwidth. Blocks or sessions are the independent units. Windows within a block only improve the measurement of that block.
3. Freeze a tolerance tied to same-state repeatability and the feature change that would threaten the A/B comparison. A repeatable state contrast above the tolerance justifies a follow-up to isolate delivery vibration versus thermal carryover. A defensibly small upper bound supports a fixed coolant setting for that mount and machine. Insufficient stability, RPM matching or precision calls for an inconclusive result.

Idle data cannot determine a wear or tool-life effect. Testing that claim would need separately replicated insert histories under each approved regime, controlled material and cutting parameters, optical wear labels and sufficient machine time. Defer that factorial extension. No lab measurement was made during this screen. [Queued hypothesis](../../experiments/coolant-vibration/hypothesis.json)
