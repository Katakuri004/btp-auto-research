# Threat list for the current premise (iteration 0 appraisal)

Skill: scientific-critical-thinking (K-Dense). Appraised claim: "At each inspection visit, a matched short cut at a common reference speed B, added to the production-speed cut A on the same worn turning insert, improves held-out mean VB estimation at unseen production speeds enough to justify the extra cycle time."

**Question and unit.**
- Population: one material lot, one insert grade, one machine.
- Intervention: adding cut B.
- Comparator: A alone, the training median, and an exposure model.
- Outcome: held-out MAE of mean VB (mm) at each scored visit.
- The claim type is predictive, not causal.
- The independent unit is the **insert**. Visits within an insert are dependent.

**Evidence available.** Desk simulation only. q-0010 found pairing gains of +0.879 and −0.116 µm against a 5 µm useful margin. There is no physical data.

## Critical (could invalidate the main conclusion)

| ID | Type | Threat | Consequence | Remedy any candidate must offer |
|---|---|---|---|---|
| S1 | Statistical conclusion | The plan has 9 inserts, and a held-out extreme speed has only 3 test inserts. The between-insert spread of an MAE difference cannot be estimated with 3 units. | Neither a positive nor a negative result would be resolvable. The desk effect (about 1 µm) is far below any plausible insert-to-insert spread. | A sensitivity or power analysis on the insert as the unit, before data collection. Otherwise change the question so the unit is cheap, such as images, readings or simulated histories with verified inputs. |
| C2 | Construct | The label noise floor. The useful margin is 5 µm. Optical mean-VB repeatability on a low-cost microscope is unmeasured here, and the angle E literature will bound it. If repeatability is at or above the margin, no model ranking at this margin is meaningful. | Reported gains could be smaller than the label error. | Measure repeatability first, and state every margin relative to it. |
| N1 | Novelty | The ingredients already exist: spindle-speed change for wear (Kaye 1993/1995), extra diagnostic cycles (Moriwaki 2004), a standardized test-machining patent (Werthwein WO2023036828A1), first-part normalization (Pusma Jurado 2026), and self-referencing (Lim 2026, milling). | Combination novelty is the weakest kind. A reviewer can call it incremental. | Either prior-art evidence that the exact comparison is missing, or a question whose answer is new knowledge rather than a new combination. |

## Important (affect interpretation)

| ID | Type | Threat | Remedy |
|---|---|---|---|
| C1 | Construct | "Common reference speed" does not hold the observation fixed. At a fixed cutting speed the RPM changes with diameter (repo M11, M03), and the temperature, chip form and contact length differ from the A cut. | Define the controlled quantity explicitly (RPM, Vc or revolutions) and verify it per pass. |
| C3 | Construct | Wear morphology shifts with speed. Built-up edge at low speed, and crater or notch wear at high speed, mean a held-out speed can change the mechanism, not just the magnitude. | Report the mechanism per speed from images. Treat cross-speed transfer as conditional on the same dominant mechanism. |
| I1 | Internal | Cut B itself wears and heats the insert. The repo's order counterexample (second-cut-history) leaves a transition term even with AB/BA balance. | Use randomized order, a first-position diagnostic, and pre/post-pair optical checks. |
| I2 | Internal | Insert and speed are nested: each speed cohort is a different set of inserts. Batch variation in carbide or coating is confounded with the held-out speed. | Use insert-level random effects, the same insert lot, and report per insert. |
| S2 | Statistical conclusion | Pseudoreplication: visits are counted as samples while inserts are the unit. | Analyse by insert, or use a mixed model with an insert random effect. |
| S3 | Statistical conclusion | Researcher degrees of freedom, from many features, models, speeds and margins. | Preregister one primary comparison. Everything else is labelled exploratory. |
| E2 | External / significance | Industry mostly changes tools by count or time. A per-visit microscope plus an extra cut costs cycle time that a count-based rule does not. | Compare against the practitioner's real baseline (count- or time-based replacement), not only against cut A. |
| F1 | Feasibility | Lathe access is unconfirmed. Wearing 9+ inserts to end of life at three speeds needs stock and machine hours that are not yet approved. | Use a design that yields a publishable result even with zero machine time, or with one short pilot. |

## Minor

- E1: one material, one grade and one machine. This is acceptable if the claim is scoped, and it is normal for B.Tech work.
- S4: extrapolation (holding out an extreme speed) and interpolation (holding out the middle) answer different questions. Pick one as primary.

## What this means for candidate generation

A replacement candidate should score well on S1, C2 and N1 together. Ideas that make the **insert** the expensive unit, and that rely on a 1–5 µm gain, are already weak on S1 and C2. The most promising directions make a cheap, high-count unit the unit of analysis (images, readings, simulated or public histories), or turn the noise floor itself into the research question.
