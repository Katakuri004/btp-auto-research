# Effect of deposit removal on flank wear readings

Group M2-G6, Mechanical Engineering, Delhi Technological University. The single-column A4 report follows the chapter style of the department example. The separate shorter two-column preprint is retained as Version 5. Student names and roll numbers are present. Keep the unsigned draft local until release is authorised.

Version 7 keeps the chapter structure of [Version 6](../bachelors-proposal-v6/README.md) and adds the work done since. New text is in chapters/photo-methods.tex (Sections 6.1 to 6.4), chapters/photo-results.tex (Sections 7.12 to 7.16), Section 2.9 and Appendix D. The abstract, aims, gaps, objectives, semester plan and conclusions were revised. The laboratory pilot is unchanged and now follows a study of public photographs.

## Compile

From the repository root use `python docs/bachelors-proposal-v7/build.py --output output/pdf --zip`. In the extracted source package use `python build.py --output build --zip`. Install Python 3.11 or later, pdfLaTeX, Biber, biblatex-ieee, New TX and the TeX packages listed in layout.tex. Pre-rendered plots and a standalone bibliography are included. Building the document needs neither an internet connection nor private data. The script compiles in a temporary directory with shell escape disabled.

## Revise

- Edit the names in metadata.tex, roll numbers in layout.tex and dates in front/cover.tex. No signatures have been applied.
- Edit chapters separately. The page breaks keep a topic together and may be removed as the text grows. The lists, numbering and references are generated.
- The local sources.bib is the cited subset of refs/library.bib. Keep citation changes in sync with the claim ledger.
- The micrograph is Fig. 7 from Seid Ahmed et al., Coatings 2017, DOI 10.3390/coatings7080127, CC BY 4.0. Credit and licence are in the caption. pair.jpg is made from two ExtraDrey photographs (public domain mark, DOI 10.15480/882.17237).
- See replication/README.md for numerical checks, image rerun and the empty laboratory worksheet. Run `python replication/photos.py` to check the network and photograph numbers. No private images are required to verify the calculations.

The report describes a proposed pilot. Machine settings, costs, booking, tolerance choices and treatment compatibility require review before a physical trial.
