# Umar, Saleem and Kim on latent wear in milling

- **Reference** M. Umar, F. Saleem and J.-M. Kim (2026). Failure-consistent degradation state-space modeling of tool wear evolution and remaining useful life in machining systems. *Engineering Failure Analysis* 190, 110751. [DOI](https://doi.org/10.1016/j.engfailanal.2026.110751).
- **Access** ABSTRACT-ONLY, [publisher abstract](https://www.sciencedirect.com/science/article/abs/pii/S1350630726002268). See [C144](../CLAIMS.md).
- **Process** Milling. Method on a public benchmark.

## Setup and method

**Milling only.** The authors combine local features from several sensors with degradation across successive machining operations. A latent state represents damage that accumulates irreversibly. The model estimates flute wear, total wear and remaining useful life with uncertainty. The reported validation uses the PHM milling benchmark (abstract).

## Evaluation and relevance

**Relevance 2/3 for methodology.** A latent damage state has prior art. In turning, compare a constrained wear trajectory with unconstrained sensor regression while allowing optical readings to fluctuate. Check whether changing the probe speed alters the observation model independently of the accumulated exposure. No turning performance follows from this milling result.

**Leakage risk UNKNOWN.** The cutter split, window overlap, signal timing, exact wear definition, sample counts, machining settings and uncertainty calibration procedure are UNKNOWN from the abstract. Verify the full method before adopting any loss or interval claim.
