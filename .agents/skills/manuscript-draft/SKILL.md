---
name: manuscript-draft
description: Draft and revise manuscript sections (introduction, literature review, methods, results, discussion, abstract, cover letter, response to reviewers) for the tool wear paper, tailored to a target journal or conference. Use this whenever the user asks to write, rewrite, shorten, restructure or polish any part of the paper, prepare a submission, or respond to reviewers.
---

# Manuscript drafting

## Before writing
1. Read `docs/venues.md` and confirm the target venue with the user. Fetch the venue's current author guidelines (word limit, structure, reference style, AI-use disclosure policy) and save a summary to `manuscript/venue-guidelines.md`.
2. Read `knowledge/reviews/novelty.md`, `evidence-matrix.md`, `docs/ml-protocol.md` and results tables. Never write results that are not in `manuscript/tables/` or `data/processed/`.

## Structure (journal default; adapt to venue)
Title → Abstract (problem, gap, method, key quantitative result, implication) → Introduction (context → gap with citations → contribution list → paper outline) → Related work (thematic, from `review-draft.md`) → Materials and methods (machine, workpiece, tool, conditions, sensors, wear measurement, dataset, model, training, evaluation protocol) → Results → Discussion (vs prior work, limits, practical meaning for tool changes) → Conclusions → Data/code availability → AI-use declaration.

## Rules
- One file per section in `manuscript/` (e.g. `02-introduction.md`). Keep human edits: if a section has `<!-- HUMAN -->` markers, edit only outside them unless asked.
- Every citation must be a verified ledger claim. Run `$verify-claims` before finishing.
- Numbers in text must match tables exactly; say where each comes from in an HTML comment.
- State limitations plainly (number of tools, one material, one machine).
- Write clearly and specifically; avoid hype words (novel, groundbreaking, robust) unless backed by a specific result.
- Include an AI-use disclosure draft consistent with the venue policy; the humans decide its final wording.
- For reviewer responses: table of comment → response → change made (with location).
