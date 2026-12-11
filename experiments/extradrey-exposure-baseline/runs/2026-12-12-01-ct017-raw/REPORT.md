# Local CT017 archive and documented path check

## Scope and provenance

The input is ExtraDrey v1.0 public bitstream `d2e51c6f-97d9-43ff-bd5c-29cfc33ab4a4`. The plan tests eleven in-band CT017 visit IDs and names three for first-pass HDF5 schema inspection. This is one edge at the matched single speed, with VBmax as the workbook target. [TUHH bitstream record](https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/d2e51c6f-97d9-43ff-bd5c-29cfc33ab4a4)

## Method and quality checks

Preflight reported approved design commit `fa28f5cc1c0b8025bea411d414a334aa96d3e3dd`. The measured transfer used curl 8.22.0 with the frozen cap and saved the public TAR in the ignored cache. The local command was `python knowledge/reviews/extradrey_ct017_inspect.py data/public/extradrey-v1/CT017_1.tar.part` in Python 3.12.10 with h5py 3.16.0. The script checked release length and MD5, listed regular members, checked both end blocks and trailing zero padding and compared the exact documented paths.

## Results

The size and MD5 matched the official record. The TAR terminator and 5,632 bytes of all-zero padding were verified. The local SHA-256 is `ac4fcde0b90bf006b30c045c56fcf451baec4aae602884f0728edff44320cac7`. The exact `CT017_1/Experiment_Data/<visit>_Data.mat` rule matched **0 of 11** keys. No HDF5 schema was opened under the rule. The download took 162.15 s and local verification took 1.83 s. [Observations](ct017-observations.json)

## Decision and next action

**Negative · retest.** The complete checked TAR contradicts the exact path assumption in this plan. Inspect the actual member names, register a corrected mapping if supported, and keep the same three visits for schema inspection. Filename availability and data alignment are separate questions.
