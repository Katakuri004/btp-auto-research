---
name: session-handoff
description: Save state at the end of every working session so the next session (or another agent) can continue without loss. Use this at the end of every session, before a long-running task stops, when context is getting long, or whenever the user says stop, pause, wrap up, hand off or "save progress".
---

# Session handoff

1. Update `knowledge/STATE.md` (overwrite, keep it under ~60 lines):
   - Current phase (search / carding / synthesis / novelty / experiments / writing / submission)
   - Done this session (3-7 bullets, with file paths)
   - Next actions, ordered, each small enough for one session
   - Blockers and questions for the humans (missing full texts, decisions needed)
   - Key numbers: papers screened / included / carded; claims verified / unverified; days to next deadline (from `docs/venues.md`)
2. Append to `knowledge/LOG.md`: `## YYYY-MM-DD` + 3-5 lines on what changed and why.
3. Add any decision made to `knowledge/DECISIONS.md` (date, decision, reason, alternatives rejected).
4. For hypothesis work, run `python scripts/research.py check`. Record what `status` should resume, dependencies that block progress, and any outstanding branch/base/head. Preserve completed and failed attempts. Only the integrator updates shared handoff files.
5. Review staged files and commit the intended experiment, code, documentation and ledger changes with message `research: <one-line summary>`. Keep private data and raw agent events outside Git. Respect approval for human-owned scope and manuscript edits.
