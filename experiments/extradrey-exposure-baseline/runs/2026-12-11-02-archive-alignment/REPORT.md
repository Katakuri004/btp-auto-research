# ExtraDrey matched single-setting archive catalogue audit

## Scope and provenance

Screen the public fallback at 230 m/min, 0.25 mm/rev and 1.6 mm depth, workbook material C45, setup SE005, batch C2839 and geometry CNMG160608-MM5. The parent IDs are CT017–CT019. Labels are maximum flank wear (VBmax), while the proposed physical A/B comparison uses mean VB. The workbook hash and official item endpoint are pinned in the [source](../../../../knowledge/reviews/extradrey_archive_audit.py). [TUHH release](https://tore.tuhh.de/entities/product/83322c14-70fe-4d09-b491-2506bd6689a3)

## Method and quality checks

Run `python knowledge/reviews/extradrey_archive_audit.py`. Preflight returned design commit `5de7c8896f5fcd5f542452de992efed924fe6930`. The script verified workbook bytes, built the common VBmax interval from the unrounded parent ranges and matched candidate catalogue filenames. The review corrected the filename join implementation before execution. Python 3.12.10 and the public requests took 5.68 s elapsed. The planned parser supports ZIP member directories and stops before archive requests for other formats.

## Results

The common label range was 0.0944187–0.190432 mm. The workbook and catalogue returned these records:

| Parent | Eligible labels in band | Archive | Catalogue bytes |
|---|---:|---|---:|
| CT017 | 11 | CT017_1.tar | 923,494,400 |
| CT018 | 9 | CT018_1.tar | 965,416,960 |
| CT019 | 18 | CT019_1.tar | 1,243,432,960 |
| Total | 38 | 3 TAR archives | 3,132,344,320 |

The [observation file](archive-observations.json) preserves public bitstream IDs and expected experiment keys. The names match the corresponding workbook edge strings. TAR member coverage and HTTP byte-range support are unobserved. Zero archive payload bytes were read.

## Decision and next action

**Inconclusive · retest.** Advance the catalogue outcome to a bounded TAR directory check. Then inspect a preregistered raw subset for experiment IDs, acquisition channel units, timing and embedded label agreement before training. A single-setting VBmax evaluation cannot answer whether a reference-speed observation transfers to another production speed.
