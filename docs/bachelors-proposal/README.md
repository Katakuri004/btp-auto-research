# When Must a Turning Insert Be Cleaned Before Flank Wear Is Measured?

This is the 9-page Bachelor's project proposal presenting a controlled removal-and-measurement protocol for carbide CNC turning inserts. Specimen collection, lathe allocation, ISO 3685 inspection, chemical approval, and testing have not yet started.

## Read and print

Open `output/pdf/CNC-TURNING-PROPOSAL.pdf` from the repository root. Format: A4 portrait, **9 balanced pages**, two-column body text (pp. 1–6), a one-page planning sheet with Tables VI–X (p. 7), Appendix A with demoted repeat-treatment algebra, bench recording sheet, and glossary (p. 8), and 24 IEEE-numbered references (p. 9). Populate `metadata.tex` (student names, institution, supervisor, and final Git release tag) before submission.

## Key revisions from the 27 December 2026 grilling review

- **Estimation framing & margin-power audit:** Replaced superiority testing against `±15 µm` (only 2.5% / 23.9% / 70.5% power at 15 / 20 / 25 µm for `N = 45/grp`, `σ = 15 µm`, `ICC = 0.3`; 227/grp for 80% at 20 µm) with estimation sizing (95% CI half-width) and a **pre-specified** TOST equivalence test (90% CI vs. `±15 µm`). Dropped the inconsistent H2 test; edge-line scatter is reported as a diagnostic.
- **Noise-floor correction:** Reports folded-normal pure-noise floors (`8.14 / 11.97 / 15.96 µm` mean `|Δ1|` and `14.1% / 31.7% / 45.3%` above `15 µm` at `σ = 10.2 / 15 / 20 µm`), side-by-side control metrics, and deposit-attributable spread `σ_exc = sqrt(max(0, s_dep² − s_clr²))`.
- **Two-track specimen & cleaning-rule design:** Preferred **Track A** (fresh inserts photographed before turning one steel at two cutting speeds, giving a known starting edge); fallback **Track B** (retired shop inserts from one named supplier with ≥20 intake photos). Predicts `|Δ1| > 15 µm` and `0.30 mm` flips via leave-one-insert-out CV from uncleaned deposit area fraction, boundary contact, and `W0`, plus a soft-mechanical vs. chemical subset.
- **Ordered decision logic & efficiency:** Replaced overlapping decision tables with an ordered flowchart (`Fig. 3`). Register `W0` to `W1*` and mark `p_j` once; move `W2` to a subset; cut `k` from 3 to 2 where pilot ANOVA supports it (reducing clicks from `87,912` to `15,642` or `6,468`). Uses CI-based pilot control stop gates (avoiding 12.1%–29.2% false fails) and station-level partial-map missingness bounds.
- **Paired-difference GUM budget & completeness:** Rebuilt Table IV for `Δ1 = W0 − W1*` (`U = 10.13 / 11.66 / 21.76 µm`), added 16-week two-semester schedule, provisional budget, risk register with fallbacks, chemical safety/EHS assessment, conclusion, and expected contributions. Moved demoted repeat-treatment `D` algebra to Appendix A.
- **Literature & standards:** Added `bushlya2024ageing`, `bertolini2023uvat`, `iso3685_1993`, `iso8688_2_1989`, `jcgm100_2008`, `bland1986agreement`, `lakens2017equivalence`, `shrout1979intraclass`, and `burdick2003msa`. Removed off-topic notch/grain/inclusion/flatness/gear citations and the synthetic model-ranking experiment. Flagged `bushlya2024ageing` and `bertolini2023uvat` (HTTP 403 on automated OA PDF fetch) and `iso3685_1993` for direct library inspection before lab work.

## Source layout

Active files loaded by `main.tex`:

| File | Contents |
|---|---|
| `metadata.tex` | Title, subtitle, personal details (empty for neutral sharing), date, repo URL, release tag placeholder |
| `settings.tex` | Compact A4 layout, typography, `\p@subsection`, TikZ/captions, IEEE biblatex config |
| `sections/00-front.tex` | Title, 166-word proposal abstract, keywords |
| `sections/01-background.tex` | ISO 3685 `0.30 mm` stake (`δ = 15 µm`), research question, estimation framing, 3 objectives, scope |
| `sections/02-literature.tex` | Search strategy & screening table (209 records), 3 error sources, `fig007.png`, Table II matrix (24 refs) |
| `sections/03-synthesis.tex` | Narrowed 4-part research gap |
| `sections/05-methods.tex` | Track A/B, single-pass registration, bench/EHS spec sheet, cleaning rule, paired-difference GUM budget, noise floor, station-level bounds |
| `sections/06-results.tex` | Margin-power audit, pilot & CI-based stop gates, workload summary |
| `sections/07-conclusions.tex` | Schedule/budget/risk/repro/AI/conclusion prose + one-page Planning Tables sheet (Tables VI–X) |
| `sections/08-appendix.tex` | Appendix A: demoted `D` algebra (Table XI), bench sheet (Table XII), glossary (Table XIII) |
| `sections/10-bibliography.tex` | IEEE reference list (24 entries, p. 9) |
| `figures/` | `edge_schematic.tex`, `workflow_tikz.tex` (ordered flowchart), `fig007.png` (CC BY 4.0), `inspection.mmd` |

Earlier legacy sections (`02-process.tex`, `02-monitoring.tex`, `04-objectives.tex`, `09-register.tex`) remain on disk unchanged (per repo Rule 8) and are excluded from the build.

## Reproducible calculations & rebuild

```powershell
py -3.12 -m unittest discover -s scripts -p "test_deposit_contrast.py" -v
py -3.12 scripts/deposit_contrast.py --report
py -3.12 docs/bachelors-proposal/build.py --zip
```

**Release tag:** The revised proposal sources, `scripts/deposit_contrast.py`, and `scripts/test_deposit_contrast.py` are published under Git tag `proposal-2026-12-27` (`metadata.tex`).

## Evidence and attribution

- All 24 cited entries map to verified rows in `knowledge/CLAIMS.md` (**15 full-text/reproduced, 9 abstract/catalogue-level, 0 missing**). `knowledge/reviews/ref-check.md`: **77/84 OK** (all 6 new journal articles OK; 7 documented thesis/standard/BIPM/uncited exceptions).
- `figures/fig007.png` reproduces Fig. 7 from [Seid Ahmed, Paiva, Covelli and Veldhuis, Coatings 7 (2017), 127](https://doi.org/10.3390/coatings7080127). © 2017 the authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Unmodified.
- Keep private images, raw coordinates, job cards, reader keys, and books outside Git and outside the source ZIP.
