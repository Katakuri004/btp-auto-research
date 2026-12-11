# Cutting-time baseline under parent-tool holdout

## Scope and provenance

Historical migration of an existing public-data check. This record preserves the method and observed outcome. The current plan format was added after the analysis. ExtraDrey public Experiment_Documentation workbook, SHA-256 checked by the shared coverage parser.

## Method and quality checks

Test an affine nonnegative-slope time model in the selected single-speed cell and matched setup/batch sensitivity. Training weighted median on the identical parent holdout folds. Same labelled rows per model, hold out whole parent IDs, preserve µm-to-mm conversion.

Run from the repository root:

```powershell
py -3.12 knowledge/reviews/extradrey_time_baseline.py
```

## Results

Elapsed time improves on the median in both the nominal cohort and the matched-setup subset. Three parent IDs in the tighter sensitivity cohort. Target is VBmax, and shared assumptions have not validated alignment of archived signals.

Source locations in the [claim ledger](../../../../knowledge/CLAIMS.md): C30. [Full record](../../../../knowledge/reviews/extradrey-coverage.md) · [Full record](../../../../knowledge/reviews/proposal-research.md)

## Decision and next action

**positive · advance.** Inspect the matched three-parent public raw subset metadata and archive headers before fitting acceleration. Token usage for the original stage is unavailable.
