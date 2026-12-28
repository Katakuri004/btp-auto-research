# Effect of deposit removal on flank wear readings

Group M2-G6, Mechanical Engineering, Delhi Technological University. The single-column A4 report follows the chapter style of the department example. The separate shorter two-column preprint is retained as Version 5. Student names and roll numbers are present. Keep the unsigned draft local until release is authorised.

Version 8 answers a [critical review](../../knowledge/reviews/proposal-v7.md) of [Version 7](../bachelors-proposal-v7/README.md) without new measurements. The title of Version 7 is kept at the user's request. The literature review keeps the Version 7 format, with one entry for each paper, and adds a comparison table and a search record. The results now describe the data and give the effect on a whole reading. The laboratory plan reads every width from the visible and the original edge and uses the signed change. The image matching work moved to an appendix.

## Compile

From the repository root use `python docs/bachelors-proposal-v8/build.py --output output/pdf --zip`. In the extracted source package use `python build.py --output build --zip`. Install Python 3.11 or later, pdfLaTeX, Biber, biblatex-ieee, New TX and the TeX packages listed in layout.tex. Pre-rendered plots and a standalone bibliography are included. Building the document needs neither an internet connection nor private data. The script compiles in a temporary directory with shell escape disabled.

## Revise

- Edit the names in metadata.tex, roll numbers in layout.tex and dates in front/cover.tex. No signatures have been applied.
- Edit chapters separately. The lists, numbering and references are generated.
- The local sources.bib is the cited subset of refs/library.bib. Keep citation changes in sync with the claim ledger.
- The micrograph is Fig. 7 from Seid Ahmed et al., Coatings 2017, DOI 10.3390/coatings7080127, CC BY 4.0. Credit and licence are in the caption. pair.jpg is made from two ExtraDrey photographs (public domain mark, DOI 10.15480/882.17237).
- See replication/README.md for numerical checks, image rerun and the empty laboratory worksheet. Run `python replication/photos.py` to check every quoted number. No private images are required to verify the calculations.

The report describes a proposed pilot. Machine settings, costs, booking, tolerance choices and treatment compatibility require review before a physical trial.
