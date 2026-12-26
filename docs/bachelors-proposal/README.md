# CNC turning bachelor's proposal

Start with `main.tex`. This edition follows the team's 25 December measurement decision. The earlier common-speed study remains in the parent directory. The specimen study is on hold pending permissions and design review.

## Read or print

The output is `output/pdf/CNC-TURNING-PROPOSAL.pdf` at the repository root. Print A4 portrait at actual size, double sided, flipping on the long edge. Page 1 is the right-hand page. Mirrored margins leave room for binding. The two-column body uses 11 pt Times-style New TX type, a 7 mm gutter and justified paragraphs. The front matter, tables, figure labels and references have their own sizes. The format is an academic article with a contents page. Adapt it if the university provides a house style.

## Edit

| File | Change here |
|---|---|
| `metadata.tex` | Names, department, institution, supervisor, date, title and repository revision. Empty name fields stay hidden. |
| `main.tex`, `settings.tex` | Reading order, page style, sizes, links, numbering, margins and colours |
| Sections 00 and 01 | Abstract, contents, notation and introduction |
| Sections 02 and 03 | Critical review, comparison matrix and gaps |
| Sections 04 and 05 | Research question, measurement definitions, experimental procedure, data and software |
| Sections 06 and 07 | Computational evidence, diagrams, limitations and conditional future work |
| Sections 08 and 09 | Precision example, blank record and dated reports with stable R identifiers |
| Section 10 | Bibliography style, two institutional theses, research assistance and credit |
| `figures/` | Editable three-state diagram and unmodified licensed figures. Other TikZ pictures live beside their discussion. |

Add text inside a `cols` block or add another block after a table or figure. The command `\pagehead{...}` starts the next topic on a fresh page. Long prose can flow across a page break. For a long table, split it between rows and add a new caption. Use labels and references for numbering. Check the rendered pages after each edit. Update future work in `sections/07-conclusions.tex`. Add a new section to `main.tex` before `\appendix` when needed.

## Build and share

From the repository root run

```powershell
py -3.12 docs/bachelors-proposal/build.py --zip
```

On Linux or macOS use `python3 docs/bachelors-proposal/build.py --zip`. Install Python 3 and a full TeX distribution with pdfLaTeX, BibTeX, New TX, TikZ and the other packages listed in `settings.tex`. Python uses only its standard library. The build runs without shell escape in a temporary directory and checks for overflowing boxes and unresolved references.

Upload the generated ZIP as a LaTeX project with `main.tex` as the entry point and pdfLaTeX as compiler, or extract it and run `python build.py` in that directory. A standalone build writes to `build/`. For a manual build, run pdfLaTeX, BibTeX on `main`, then pdfLaTeX twice. In the repository, update `refs/library.bib` and the evidence ledgers. The source bundle includes a snapshot called `library.bib`. Keep that snapshot out of the tracked source directory.

## Evidence and reuse

- The computation revision is in `metadata.tex`. Keep reports and chart values synchronized. The register includes one stopped run. The four design revisions without results are excluded. Preserve earlier R identifiers when adding new rows.
- This edition has 50 numbered references and two directly linked university theses. The search and claim ledgers are in `knowledge/`. The search was exploratory.
- The sample-size example is an explanatory calculation. The earlier two-group precision table cannot estimate power for a three-state contrast on one corner.
- Figures `fig005.png` and `fig007.png` reproduce Figs. [5](https://mdpi-res.com/d_attachment/coatings/coatings-07-00127/article_deploy/html/images/coatings-07-00127-g005.png) and [7](https://mdpi-res.com/d_attachment/coatings/coatings-07-00127/article_deploy/html/images/coatings-07-00127-g007.png) from [Seid Ahmed, Paiva, Covelli and Veldhuis, Coatings 7 (2017), 127](https://doi.org/10.3390/coatings7080127). © 2017 the authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No modifications. Keep attribution with the images.
- Keep the portable source free of private data, job records, books and credentials.
