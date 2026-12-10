---
name: synthesize-review
description: Consolidate paper cards into a taxonomy, evidence matrix, trend analysis and literature-review text for tool wear monitoring in turning. Use this whenever the user asks to consolidate, compare, synthesise, map the field, build a comparison table, write or update the literature review / related-work section, or asks "what does the literature say about X", even mid-way through reading.
---

# Synthesis and review writing

Synthesis reads only from `knowledge/cards/` and `knowledge/CLAIMS.md`. If a needed fact is not in a card, card the paper first (`$paper-card`).

## Outputs (all in `knowledge/reviews/`)
1. `evidence-matrix.md`: one row per carded paper, columns: citekey, process, material, tool, sensors, dataset (public?), labels, model family, physics integration, split scheme, leakage risk, best metric, generalisation tested, code/data open. Regenerate from cards; do not hand-edit.
2. `taxonomy.md`: the field organised along axes (sensing modality → signal processing → model family → learning setting → physics integration → deployment). Count papers per cell. Cells with few or zero turning papers are candidate gaps.
3. `trends.md`: papers per year per model family and per sensor; shift from features+classical ML to deep learning to hybrid/physics-informed/transfer; what fraction report cross-condition validation.
4. `review-draft.md`: prose, organised by theme (not paper-by-paper). Each paragraph: claim → supporting citations → disagreement or limits → what it means for us.

## Writing rules
- Synthesise, do not list. Bad: "A did X. B did Y." Good: "Most vibration-based studies on hardened steel report R² > 0.9 [a, b, c], but all used random window splits; the two that held out whole tools [d, e] report substantially lower accuracy."
- Every citation must point to a ledger claim; mark unverified ones `[UNVERIFIED]` so `$verify-claims` catches them.
- Keep milling evidence clearly labelled as such.
- Quantify where possible (counts from the matrix) rather than vague words like "many".
- Log notable judgement calls in `knowledge/DECISIONS.md`.
