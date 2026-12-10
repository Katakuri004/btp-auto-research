---
name: lit-search
description: Systematic, logged literature search for ML-based tool wear monitoring and prediction in CNC turning. Use this whenever the user asks to find papers, expand or update the literature corpus, run a search sprint, check for new publications, do snowballing (forward/backward citations), or screen search results, even if they just say "find more papers" or "what's new on tool wear".
---

# Literature search (PRISMA-style, logged)

Goal: a reproducible corpus. Every query, every hit count and every include/exclude decision is written to disk so the search can be reported in a PRISMA flow diagram later.

## Inputs
- `docs/research-brief.md` for the team-approved scope and inclusion/exclusion criteria. While it is incomplete, use `docs/project-scope.md` or the user's current request for explicitly exploratory searches. Record the provisional criteria. Use an approved brief for formal systematic review counts.
- `knowledge/SOURCES.md` for what is already screened (deduplicate by DOI, then by normalised title).

## Tools, in order of preference
1. Web search and public scholarly indexes (e.g. Crossref, DataCite, OpenAlex, Semantic Scholar) for discovery. Open publishers or university repositories for evidence.
2. The team's Zotero library or `refs/` for full texts they obtained legally. Use only legal access routes.

## Query bank (combine, adapt, log each one)
- Core: ("tool wear" OR "flank wear" OR "tool condition monitoring" OR "remaining useful life") AND (turning OR lathe) AND (machine learning OR deep learning OR neural network)
- Sensors: + (cutting force OR vibration OR acoustic emission OR spindle current OR motor power OR machine vision OR sound)
- Methods: + (LSTM OR CNN OR transformer OR Gaussian process OR physics-informed OR transfer learning OR domain adaptation OR digital twin)
- Materials: + (Inconel OR titanium OR AISI 4140 OR stainless steel OR hardened steel) as relevant to our brief
- Reviews first: add "review" OR "survey" to map the field quickly, then mine their reference lists.

## Procedure
1. Read the brief. Draft 4-8 queries and append the date, source, exact queries, filters (years, doc type), and hit counts to `knowledge/search-log.md`. Label the displayed count when an engine returns only a ranked subset.
2. Retrieve top results (by relevance, then by citations). Deduplicate against `SOURCES.md`.
3. Title/abstract screen against the criteria. Add every screened item to `SOURCES.md`:
   `| citekey | title | year | venue | DOI | process (turning/milling/other) | decision (include/exclude/maybe) | reason | access (OA/zotero/none) |`
4. Snowball from included reviews and the 5 most relevant primary papers: backward (references) and forward (cited-by) via Semantic Scholar/OpenAlex. Log as separate search rounds.
5. Add BibTeX for included DOI records to `refs/library.bib` from Crossref or DataCite. Record durable links for resources that use other identifiers, such as patent publications.
6. Update the formal PRISMA counts for approved systematic rounds. Record exploratory round counts separately, with any limits on retrieval.
7. Queue included papers for `$paper-card`, prioritising: reviews, turning-specific, open datasets, highly cited, last 3 years.

## Quality bar
- Report counts honestly, including zero-hit queries.
- Prefer Q1/Q2 journals and A/A* venues, but do not exclude on venue alone; log venue quality in `SOURCES.md`.
- Flag predatory-looking venues (`> CHECK VENUE`) rather than silently including them.
