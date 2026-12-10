---
name: paper-card
description: Read one paper and produce a structured, verifiable extraction card for tool wear / tool condition monitoring research. Use this whenever the user asks to read, summarise, extract, review, or "process" a paper, PDF, DOI or Zotero item, or to work through the reading queue, even if they only say "go through these papers".
---

# Paper card (structured extraction)

One card per paper at `knowledge/cards/<citekey>.md`. Cards are the atomic unit of the review: synthesis and writing must read from cards, not from memory.

## Procedure
1. Get the best legal text: Zotero full text, open-access PDF, or abstract. Record which in `access`.
2. Fill the template below. Use `UNKNOWN` for anything not stated. Use `N/A` only when truly not applicable.
3. For every number you copy (RMSE, R², VB limits, cutting speeds), note the location (Table 3, Fig. 5, Sec. 4.2).
4. Add 2-6 key claims to `knowledge/CLAIMS.md` with status `UNVERIFIED` (they become verified in `$verify-claims`).
5. Mark the paper `carded` in `SOURCES.md`.

## Card template
```markdown
# <citekey>: <short title>
- **Full ref**: authors, year, title, venue, DOI
- **Access**: FULLTEXT | ABSTRACT-ONLY | METADATA-ONLY
- **Process**: turning | milling | drilling | other  (if not turning, say why it is still relevant)
- **Paper type**: primary experiment | dataset | method on public data | review | theory/model

## Experimental setup
- Machine / tool holder:
- Workpiece material (+ hardness):
- Tool: substrate, coating, insert geometry (ISO code if given):
- Cutting conditions: Vc (m/min), f (mm/rev), ap (mm); number of conditions:
- Cooling: dry | MQL | flood | cryogenic
- Wear measured: VB / VBmax / KT / notch / BUE / other; how (microscope, vision, profilometer); interval
- Tool-life criterion used (e.g. VB = 0.3 mm per ISO 3685):

## Data
- Sensors (type, model, placement, sampling rate):
- Dataset: name, public/private, link, size (# tools, # runs, # samples)
- Labels: continuous VB | classes (fresh/worn/failed) | RUL

## Method
- Preprocessing / segmentation:
- Features: time | frequency | time-frequency | learned
- Model(s):
- Physics / domain knowledge integration: none | features | loss | hybrid model
- Baselines compared:

## Evaluation (critical)
- Split scheme: random windows | by run | leave-one-tool-out | by condition | external dataset
- **Leakage risk**: LOW | MEDIUM | HIGH (explain; random splits of windows from the same tool = HIGH)
- Metrics and best values (with location in paper):
- Generalisation tested across conditions/materials/machines?
- Uncertainty quantification?
- Code / data available?

## Assessment
- Main contribution (1-2 sentences, our words):
- Limitations stated by authors:
- Limitations we see:
- Relevance to our study (0-3) and why:
- Ideas it gives us:
```

## Rules
- Paraphrase; quote at most one short phrase per paper, and only if the exact wording matters.
- If access is ABSTRACT-ONLY, leave method/evaluation fields `UNKNOWN` unless the abstract states them. Add to `knowledge/STATE.md` a request for the full text.
