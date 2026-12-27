# Bibliography metadata check (2026-12-28)

Checked 41 entries. MISMATCH 10, OK 31

The final section documents the registry exceptions. The main project bibliography has a separate [report](ref-check.md).

| Key | Status | Details | Registry DOI | Registry |
|---|---|---|---|---|
| hoier2019transfer | MISMATCH | title similarity 0.64; year 2019, registry: 1997; first author hoier, registry: missing | 10.1016/s0026-0657(97)86709-4 | Crossref |
| latifzada2013estimation | MISMATCH | title similarity 0.55; year 2013, registry: 1995; first author latifzada, registry: Lim | 10.1016/0043-1648(95)80019-0 | Crossref |
| iso3685_1993 | MISMATCH | title similarity 0.19; first author iso, registry: Kukla | 10.1093/oso/9780195075106.003.0006 | Crossref |
| iso8688_2_1989 | MISMATCH | title similarity 0.52; first author iso, registry: Lo Casto | 10.1016/0043-1648(89)90163-4 | Crossref |
| jcgm100_2008 | MISMATCH | first author metrology, registry: missing | 10.59161/jcgm100-2008e | Crossref |
| jcgm106_2012 | MISMATCH | first author metrology, registry: missing | 10.59161/jcgm106-2012 | Crossref |
| iso14253_1_2017 | MISMATCH | year 2017, registry: None; first author iso, registry: missing | 10.3403/30333695 | Crossref |
| ctu20696006 | MISMATCH | first author prague, registry: missing | 10.5281/zenodo.20696006 | DataCite |
| vicomtech_wear | MISMATCH | title similarity 0.00; year 2024, registry: None; first author vicomtech, registry: missing | 10.7287/peerj.preprints.1947v1/supp-2 | Crossref |
| elte_tcm_46k | MISMATCH | first author falah, registry: missing | 10.57967/hf/6145 | DataCite |
| seidahmed2017volume | OK | - | 10.3390/coatings7080127 | Crossref |
| ahmed2017edge | OK | - | 10.3390/ma10111230 | Crossref |
| hoier2018topography | OK | - | 10.1016/j.procir.2018.08.239 | Crossref |
| saketi2019ti64 | OK | - | 10.3390/ma12172822 | Crossref |
| parsi2020duplex | OK | - | 10.1007/s42452-020-03570-9 | Crossref |
| holmberg2024alloy | OK | - | 10.1007/s00170-023-12727-w | Crossref |
| bushlya2024ageing | OK | - | 10.1016/j.cirp.2024.04.061 | Crossref |
| bertolini2023uvat | OK | - | 10.1016/j.wear.2023.204785 | Crossref |
| baskutis2026bue | OK | - | 10.3390/coatings16091117 | Crossref |
| holst2025segmentation | OK | - | 10.18154/rwth-2025-01423 | DataCite |
| kretschmer2023stripping | OK | - | 10.1016/j.surfcoat.2023.129914 | Crossref |
| lazar2024registration | OK | - | 10.3390/s24237458 | Crossref |
| daicu2022methodology | OK | - | 10.3390/sym14030469 | Crossref |
| xiang2026optical | OK | - | 10.1007/s11740-026-01468-w | Crossref |
| pan2026masklennet | OK | - | 10.3390/jmmp10080286 | Crossref |
| tandler2026sawing | OK | - | 10.1007/s11740-026-01477-9 | Crossref |
| sirtuli2025notch | OK | - | 10.1016/j.wear.2025.205942 | Crossref |
| svenningsson2026notch | OK | - | 10.3390/machines14030297 | Crossref |
| twardowski2019hardened | OK | - | 10.3390/ma12193091 | Crossref |
| bland1986agreement | OK | - | 10.1016/s0140-6736(86)90837-8 | Crossref |
| lakens2017equivalence | OK | - | 10.1177/1948550617697177 | Crossref |
| shrout1979intraclass | OK | - | 10.1037/0033-2909.86.2.420 | Crossref |
| burdick2003msa | OK | - | 10.1080/00224065.2003.11980232 | Crossref |
| riley2019_cont | OK | - | 10.1002/sim.7993 | Crossref |
| riley2019_bin | OK | - | 10.1002/sim.7992 | Crossref |
| riley2020_bmj | OK | - | 10.1136/bmj.m441 | Crossref |
| vansmeden2019 | OK | - | 10.1177/0962280218784726 | Crossref |
| collins2024tripodai | OK | - | 10.1136/bmj-2023-078378 | Crossref |
| schibsdat2026extradrey | OK | - | 10.15480/882.17237 | DataCite |
| zenodo19239341 | OK | - | 10.5281/zenodo.19239342 | DataCite |
| nonastreda2025 | OK | - | 10.17632/m892d2wtzh.1 | DataCite |

## Manual identifier checks for the V3 LaTeX edition

The automatic check above covers all 41 records in [refs_v3.bib](../../docs/bachelors-proposal-v3/refs_v3.bib). The PDF cites 34. The ten flags fall into two groups. Six records have no DOI in the bibliography, so the checker suggested unrelated or alternative records. Four registry records lack a parsed first-author surname. No suggested DOI was imported.

| Record | What was checked on 28 December 2026 |
|---|---|
| Hoier and Latifzada | [Chalmers dissertation record](https://research.chalmers.se/publication/511696) and [Uppsala thesis title page](https://www.diva-portal.org/smash/get/diva2:665068/FULLTEXT01.pdf) match titles, authors and years. |
| ISO standards | The catalogue supports the designations and titles of [3685:1993](https://www.iso.org/standard/9151.html), [8688-2:1989](https://www.iso.org/standard/16092.html) and [14253-1:2017](https://www.iso.org/standard/70137.html). Access to the complete standards remains unconfirmed. |
| JCGM 100 and 106 | The [BIPM publications list](https://www.bipm.org/en/committees/jc/jcgm/publications) gives the titles, years and both cited identifiers. |
| Vicomtech | The [repository commit](https://github.com/Vicomtech/dataset-machine-tool-wear/commit/fa7941101847541cdd31339d6481ee61d152d80f) is from 2024. The CSV matches the project's recorded SHA-256 prefix. |
| CTU and ELTE | [DataCite for CTU](https://api.datacite.org/dois/10.5281/zenodo.20696006) lists Czech Technical University in Prague first. [DataCite for ELTE](https://api.datacite.org/dois/10.57967/hf/6145) lists Alireza Falah first. Both use free-text creator names. |

The LaTeX bibliography now credits the registered dataset creators and uses the titles recorded by DataCite for CTU, ELTE, [Brili](https://api.datacite.org/dois/10.5281/zenodo.19239342) and [Truchan and Ahmadi](https://api.datacite.org/dois/10.17632/m892d2wtzh.1). This check covers metadata only. A full claim-by-claim audit of V3 remains separate.
