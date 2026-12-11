# ExtraDrey supports a matched replicated speed transfer

## Scope and provenance

Historical migration of an existing public-data check. This record preserves the method and observed outcome. The current plan format was added after the analysis. ExtraDrey public Experiment_Documentation workbook (DOI 10.15480/882.17237), pinned SHA-256 in the import script.

## Method and quality checks

Evaluate exact material/feed/depth cells, with repeated parent IDs removed from compared speeds. Available public workbook and the lab design's minimum three parent IDs per speed. Confirm units, numeric labels, group IDs, overlap and workbook digest.

Run from the repository root:

```powershell
py -3.12 knowledge/reviews/extradrey_coverage.py
```

## Results

Zero eligible matched speed pairs and zero eligible matched triples. Counts refer to publicly labelled parent IDs, not a raw signal audit or proof of physical tool mapping.

Source locations in the [claim ledger](../../../../knowledge/CLAIMS.md): C29. [Full record](../../../../knowledge/reviews/extradrey-coverage.md)

## Decision and next action

**negative · drop.** Use this workbook only for the separately tracked single-speed fallback unless a better release arrives. Token usage for the original stage is unavailable.
