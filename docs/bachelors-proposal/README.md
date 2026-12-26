# Investigation of tool wear in CNC turning

This is the article-style bachelor's proposal on the measurement of flank wear when workpiece material adheres to the tool. The team has yet to authorize specimen collection and treatment. The earlier common-speed study remains in the parent directory.

## Read and print

Open `output/pdf/CNC-TURNING-PROPOSAL.pdf` from the repository root. Print A4 portrait, actual size, double sided, flipping on the long edge. Page 1 belongs on the right. The article has a centred title, full-width abstract and keywords, a compact contents list, justified 12 pt Times-style text, 25.4 mm margins and a 7.62 mm column gap. The references use IEEE numbering. Check the university or publisher's own template before submission.

## Edit the article

Open `main.tex` to see the reading order. Edit the section files directly. LaTeX updates the contents, citations, figure numbers and table numbers when rebuilt.

| File | What to edit |
|---|---|
| `metadata.tex` | Student names, department, institution, supervisor, title and evidence revision. Personal details stay hidden until supplied. |
| `settings.tex` | Typography, page layout, captions, references and links |
| `sections/00-front.tex` and `01-background.tex` | Title, abstract, keywords, contents and introduction |
| `sections/02-literature.tex` | Exposure, materials and deposit removal. This file also loads the other two review files. |
| `sections/02-process.tex` and `02-monitoring.tex` | Cutting conditions, metrology, sensing, model evaluation and the limits of the available evidence |
| `sections/03-synthesis.tex` and `04-objectives.tex` | Summary, gaps, objectives and interpretation criteria |
| `sections/05-methods.tex` | Measurements, controls, analysis plan, data provenance and software |
| `sections/06-results.tex` and `07-conclusions.tex` | Computational evidence, limitations, conditional future work and disclosures |
| `sections/08-appendix.tex` and `09-register.tex` | Precision example, blank measurement record and links to individual run reports |
| `sections/10-bibliography.tex` | Reference list layout |
| `figures/` | Two published images, Mermaid text, diagram configuration and rendered vector PDFs |

Add paragraphs where they belong. Use `\begin{wide} ... \end{wide}` for full-width tables and `\label`, `\ref` and `\citep{key}` for cross-references. The main text flows continuously in two columns. Reserve page breaks for major divisions. Edit future work in section file 07.

## Rebuild and share

Install Python 3 and a full TeX distribution with pdfLaTeX, Biber, biblatex-ieee, csquotes, New TX and the other packages in `settings.tex`. Run the following from the repository root.

```powershell
py -3.12 docs/bachelors-proposal/build.py --zip
```

On macOS or Linux use `python3 docs/bachelors-proposal/build.py --zip`. The script uses the Python standard library, works in a temporary directory, disables shell escape and checks for overflowing boxes and unresolved citations.

The generated ZIP includes the figures and a snapshot of `refs/library.bib` named `library.bib`. Extract it and run `python build.py` to produce the article under `build/`, or import the ZIP as a LaTeX project with `main.tex` as the entry point. For a manual build run pdfLaTeX, Biber on `main`, then pdfLaTeX three times. Keep the repository bibliography in `refs/library.bib`. Update the evidence ledgers before adding a source.

### Update the workflows

The printed figures already exist. Rebuild them only when changing the Mermaid sources or their shared style. With Mermaid CLI 11.12.0 and a compatible Chromium installed, run these commands inside `figures/` and then rebuild the report.

```sh
mmdc -c mermaid.json -i inspection.mmd -o inspection.pdf --pdfFit -b white
mmdc -c mermaid.json -i evaluation.mmd -o evaluation.pdf --pdfFit -b white
```

Use `-p path/to/puppeteer.json` if a local browser path is required. Keep the two diagrams and their sources together. Check every rendered page before sharing.

## Evidence and reuse

- The register links to a fixed Git revision. Keep report identifiers stable. It includes a stopped run and excludes design revisions without results.
- The exploratory review and the paper's other sections cite 67 works, including two university theses. Consult `knowledge/search-log.md`, `knowledge/cards/` and `knowledge/CLAIMS.md` for the access level and supporting passages.
- The pilot precision example is an explanatory calculation. The earlier two-group calculation cannot establish power for the three-state contrast on one corner.
- Figures `fig005.png` and `fig007.png` reproduce Figs. [5](https://mdpi-res.com/d_attachment/coatings/coatings-07-00127/article_deploy/html/images/coatings-07-00127-g005.png) and [7](https://mdpi-res.com/d_attachment/coatings/coatings-07-00127/article_deploy/html/images/coatings-07-00127-g007.png) from [Seid Ahmed, Paiva, Covelli and Veldhuis, Coatings 7 (2017), 127](https://doi.org/10.3390/coatings7080127). © 2017 the authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No modifications. Keep attribution with the images.
- Keep private measurements, job records, books and credentials out of the source package.
