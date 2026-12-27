# Bachelor's Research Proposal (Version 3)

**Title:** *Effect of Adhered Material Removal on Optical Flank-Wear Measurement in Carbide CNC Turning: Protocol, Uncertainty, and Feasibility Analysis*

## Contents

- `CNC-TURNING-PROPOSAL-V3.pdf` — Publication-grade A4 PDF rendered via headless Google Chrome from `proposal_v3.html` with embedded vector diagrams and figures.
- `build_html_pdf.py` — Deterministic Python builder generating `proposal_v3.html` and rendering `CNC-TURNING-PROPOSAL-V3.pdf` (single source of truth for IEEE citation numbering, tables, math typography, and figure cross-references).
- `main.tex`, `metadata.tex`, `settings.tex`, `sections/*.tex`, `refs_v3.bib`, `build.py` — Clean, editable LaTeX source bundle covering all 20 proposal sections (`pdflatex` + `biber`).
- `figures/` — Optimized figures copied from verified `v3/` experiment outputs plus bespoke vector SVG diagrams (`fig_geometry_zoneb.svg`, `fig_decision_flowchart.svg`, `fig_pipeline_arch.svg`) and the CC BY 4.0 scanning electron micrograph from Seid Ahmed et al. (2017, Fig. 7).

## Rebuilding the PDF (Headless Chrome)

```bash
PY=/Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/.venv/bin/python
$PY docs/bachelors-proposal-v3/build_html_pdf.py
```

## Compiling the LaTeX Source Bundle

On any environment with TeX Live / MiKTeX (`pdflatex` and `biber`):

```bash
python3 docs/bachelors-proposal-v3/build.py --zip
```

## Verification Notes

- All numerical results in Section 9 (Preliminary Computational Results) come directly from executed, unit-tested scripts under `v3/stats/`, `v3/uncertainty/`, `v3/experiments/e04_registration/`, `v3/experiments/e05_e07_vision/`, `v3/experiments/e08_e09_e14_sim/`, and `v3/experiments/e13_cleaning_rule/`.
- **Zero physical turning inserts have been machined, treated, or measured.** All physical laboratory workflows are conditional on institutional equipment, supplier, and EHS approvals.
- Personal name, institution, and supervisor fields in `metadata.tex` and the PDF title block are intentionally blank for neutral sharing prior to submission.
- All INR cost ranges are planning estimates (`ESTIMATE — no vendor quote`).
