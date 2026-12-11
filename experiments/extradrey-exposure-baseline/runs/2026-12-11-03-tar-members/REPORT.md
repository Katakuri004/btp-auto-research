# ExtraDrey bounded TAR read feasibility

## Scope and provenance

Test whether bounded TAR header reads reveal one visit within the overlapping VBmax interval for each of the three matched single-setting parents. The exact TUHH archive IDs and 38 expected visit keys are in the [catalogue record](../2026-12-11-02-archive-alignment/archive-observations.json). The release documents uncompressed edge TARs and `Experiment_Data/ES0XX_YYY_Data.mat` member names. [Official release README](https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/adf1b408-a9ed-4136-994c-d9b97bdcbcab/content)

## Method and quality checks

Preflight reported approved design commit `5f5ee9e0295021ac9c68a680625e6862dbe66af6`. Run `python knowledge/reviews/extradrey_tar_audit.py`. On each archive the script tried bounded exact-range header access, then a bounded stream read. The checker accepted exactly the requested HTTP 206 range before counting bytes. Python 3.12.10 and the network calls took 131.55 s. No TAR file was saved, and no MATLAB data was decoded.

## Results

| Parent | Expected visits | Bytes accepted by range | Regular headers by range | Regular headers in prefix |
|---|---:|---:|---:|---:|
| CT017 | 11 | 10,245 | 5 | 7 |
| CT018 | 9 | 11,781 | 6 | 7 |
| CT019 | 18 | 11,269 | 5 | 7 |

Each range scan reached the soft time limit. Each streaming scan reached its 64 MiB cap. The first parsed member for every parent was its `Experiment_Data` directory. Neither backend read a regular MATLAB member header within its budget. Archive-wide key coverage and label alignment remain unresolved. [Observations](tar-observations.json)

## Decision and next action

**Inconclusive · retest.** Exact range support is useful, but small remote seeks are too slow for this directory audit under the tested deadline. A new bounded attempt can retain and verify the smallest public TAR (`CT017_1.tar`, 923,494,400 bytes) locally, inspect the exact visit keys by member name, and test raw field access. Limit any initial raw result to that parent and leave whole-parent prediction for an aligned multi-parent sample.
