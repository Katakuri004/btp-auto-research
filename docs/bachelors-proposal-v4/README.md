# CNC turning bachelor's proposal

A4 preprint with a full-width title, abstract and linked contents, followed by two-column text, MLA-style author and locator citations, and an alphabetical Works Cited. The project brief specifies the section order. The two-column layout is an engineering preprint adaptation of MLA.

## Build

Install Python 3, pdfLaTeX, Biber and the TeX packages listed in `settings.tex`, including `biblatex-mla`, New TX and microtype. From the repository root use

```
python docs/bachelors-proposal-v4/build.py --output output/pdf --zip
```

In the standalone ZIP, run `python build.py --output build --zip` from the extracted folder. It includes both final figures and the bibliography. No raw datasets, network connection or shell escape are needed once the TeX packages are installed.

## Edit

- `metadata.tex` holds the students, roll numbers, group, supervisor and optional institution. The students supplied no institution name. Review identifiers before sharing publicly.
- `sections/` follows the requested order. The linked contents in `00-front.tex` use automatic page numbers. Keep the labels and contents wording aligned after a heading change.
- `figures/steel.jpg` reproduces Seid Ahmed et al., Coatings 7 (2017), [figure 7](https://doi.org/10.3390/coatings7080127), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No changes to the published image.
- `figures/evidence.pdf` plots public-image matches and synthetic errors. In the full checkout, run `python docs/bachelors-proposal-v4/evidence.py` with Matplotlib installed to check six archived analyses and regenerate the plot. The standalone ZIP includes the final vector file.
- `sources.bib` is the preprint citation subset. See the repository's `knowledge/reviews/proposal-v4.md` for the numerical and citation checks. The simulation results describe assumed cases. The pilot remains a proposal.

Print A4 at actual size, duplex on the long edge. The article includes personal academic identifiers.
