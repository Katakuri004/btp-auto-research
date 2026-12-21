# Al-Azmi, Al-Habaibeh and Abbas on selecting sensors in turning

- **Reference** A. Al-Azmi, Amin Al-Habaibeh and Jabbar Abbas (2023). Sensor fusion and the application of artificial intelligence to identify tool wear in turning operations. *The International Journal of Advanced Manufacturing Technology* 126, 429–442. [DOI](https://doi.org/10.1007/s00170-023-11113-w).
- **Access** FULLTEXT, [open article](https://link.springer.com/article/10.1007/s00170-023-11113-w). See [C131–C132](../CLAIMS.md).
- **Process** Turning. Experiment on sensor and feature selection.

## Experimental setup and data

Stainless steel on a lathe with cemented carbide inserts (Sandvik Coromant P25). The authors give 30 mm stock diameter, spindle speed 1000 rev/min and f 0.05 mm/rev (§3.1, Fig. 3). Actual Vc over the runs, ap, hardness, cooling, holder and ISO insert geometry are UNKNOWN. They visually monitored wear (§4.1). A numerical mean-VB criterion and per-visit optical profiles are UNKNOWN.

Force in three directions came from a Kistler 9257A. The authors also monitored strain, vibration, acoustic emission and sound and list a sampling rate of 1 ksample/s (§3.1). Five tools went through wear histories (§4.3). The LVQ output distinguishes normal and worn states (§4.3.1). Independent parent identity and counts of losses per channel and stage are UNKNOWN.

## Method and evaluation

The authors compared feature combinations ranked by sensitivity, using time statistics, spectra and wavelets (§§3.2 and 4.1–4.3). Their comparisons include learning vector quantisation and novelty detection. They report the highest average sensitivity for strain and vibration (Fig. 13). That ranking does not estimate a gain in mean VB error. Both methods gave an early warning on tool 2 (§4.3).

**Leakage risk high for an unseen-tool interpretation.** Two tools were used to train the LVQ model and all five entered evaluation (§4.3.1). An estimate restricted to independently held-out inserts, uncertainty for a continuous width and cross-speed transfer are UNKNOWN. The data statement offers access on request. The modified selection code is proprietary.

## Assessment

**Relevance 3/3.** This is relevant prior art for choosing which sensors to pay for. It leaves open whether the same sensor improves a paired observation-speed contrast on unseen inserts. The authors flag difficulty confirming intermediate tool condition (§4.3.1). Preserve timed optical targets, use disjoint training and test inserts, report channel availability through late wear and retain an all-visit comparison using a predefined fallback.

**Follow-up.** Seek per-tool exclusions and exact timing of intermediate condition labels before any direct comparison.
