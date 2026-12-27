# Bachelor's Research Proposal (Version 3)

**Title:** *Effect of Adhered Material Removal on Optical Flank-Wear Measurement in Carbide CNC Turning: Protocol, Uncertainty, and Feasibility Analysis*

## LaTeX edition

The compiled [A4 PDF](../../output/pdf/CNC-TURNING-PROPOSAL-V3.pdf) and [portable source ZIP](../../output/pdf/CNC-TURNING-PROPOSAL-V3-SOURCE.zip) are in `output/pdf/` in the repository. The HTML edition here has different pagination and an earlier bibliography. The two renderers have separate text sources.

With Python, pdfLaTeX and Biber available, run this from the repository root. The output directory keeps the HTML edition intact.

```bash
python docs/bachelors-proposal-v3/build.py --output output/pdf --zip
```

From an extracted source ZIP, run `python build.py --output build --zip`. All required TeX sources, figures and references are included. No research datasets or experiment packages are needed to typeset the proposal.

## Repository contents

- `CNC-TURNING-PROPOSAL-V3.pdf` — Publication-grade A4 PDF rendered via headless Google Chrome from `proposal_v3.html` with embedded vector diagrams and figures.
- `build_html_pdf.py` — Deterministic Python builder generating `proposal_v3.html` and rendering `CNC-TURNING-PROPOSAL-V3.pdf` (single source of truth for IEEE citation numbering, tables, math typography, and figure cross-references).
- `main.tex`, `metadata.tex`, `settings.tex`, `sections/*.tex`, `refs_v3.bib`, `build.py` — Clean, editable LaTeX source bundle covering all 20 proposal sections (`pdflatex` + `biber`).
- `figures/` — Optimized figures copied from verified `v3/` experiment outputs plus bespoke vector SVG diagrams (`fig_geometry_zoneb.svg`, `fig_decision_flowchart.svg`, `fig_pipeline_arch.svg`) and the CC BY 4.0 scanning electron micrograph from Seid Ahmed et al. (2017, Fig. 7).

## Rebuilding the PDF (Headless Chrome)

```bash
PY=/Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/.venv/bin/python
$PY docs/bachelors-proposal-v3/build_html_pdf.py
```

## Verification Notes

- The preliminary computational results (Section 7 in LaTeX) draw on the scripts under `v3/stats/`, `v3/uncertainty/`, `v3/experiments/e04_registration/`, `v3/experiments/e05_e07_vision/`, `v3/experiments/e08_e09_e14_sim/`, and `v3/experiments/e13_cleaning_rule/`.
- **Zero physical turning inserts have been machined, treated, or measured.** All physical laboratory workflows are conditional on institutional equipment, supplier, and EHS approvals.
- Personal name, institution, and supervisor fields in `metadata.tex` and the PDF title block are intentionally blank for neutral sharing prior to submission.
- All INR cost ranges are planning estimates (`ESTIMATE — no vendor quote`).
