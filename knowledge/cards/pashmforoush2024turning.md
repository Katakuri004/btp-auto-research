# Pashmforoush and colleagues on inferring wear from cutting force

- **Reference** F. Pashmforoush, A. Ebrahimi Araghizad and E. Budak (2024). Physics-informed tool wear prediction in turning process: A thermo-mechanical wear-included force model integrated with machine learning. *Journal of Manufacturing Systems* 77, 266–283. [DOI](https://doi.org/10.1016/j.jmsy.2024.09.008).
- **Access** ABSTRACT-ONLY, [university abstract](https://research.sabanciuniv.edu/id/eprint/50458/). See [C142](../CLAIMS.md).
- **Process** Turning. Hybrid force modelling and experiment.

## Setup and method

The authors describe turning experiments with Steel 1050 and Ti6Al4V. They account for flank wear and edge forces in a thermomechanical force model, then improve its predictions with machine learning. An inverse model trained on model-generated data uses cutting forces and machining inputs to estimate wear length (abstract, paragraphs 2–5).

## Evaluation and relevance

**Relevance 3/3.** This work establishes a precedent for combining a mechanical forward model and learned inversion. Our accelerometer senses a structural response. Test whether controlling for the response at each speed improves wear estimation before attempting a force interpretation.

**Leakage risk UNKNOWN.** Whole-insert separation, Vc, f, ap, sensor timing, counts, the exact optical target and test-set independence from force-model calibration are UNKNOWN from the abstract. Obtain the journal article and verify both stages of the split.

**Related lead.** See the [co-author’s thesis](https://research.sabanciuniv.edu/id/eprint/51721/1/10663451.pdf#page=96), Chapter 6, Fig. 34 and §§6.2 and 6.3.3. Check experimental overlap before pooling. C142 relies on the journal abstract alone.
