# Mixed-tool validation can reverse model ranking

## Scope and provenance

Historical migration of an existing public-data check. This record preserves the method and observed outcome. The current plan format was added after the analysis. Vicomtech feature CSV pinned at fa794110; script checks the release hash.

## Method and quality checks

Compare held-out and mixed-tool rows with the same test rows and training counts. Training-only median, ridge and 5-NN on the same tool-fold draws. Pinned Vicomtech CSV; use test split invariants in reproducible benchmark.

Run from the repository root:

```powershell
py -3.12 knowledge/reviews/public_benchmark.py
```

## Results

Training median is best on unseen tool IDs. 5-NN MAE rises from 59.72 to 104.73 in native units. One public export and three models; label origin and chronological alignment unresolved.

Source locations in the [claim ledger](../../../../knowledge/CLAIMS.md): C22. [Full record](../../../../knowledge/reviews/public-benchmark.md)

## Decision and next action

**positive · advance.** Preserve whole-insert split in the main study; this audit addresses evaluation design. Token usage for the original stage is unavailable.
