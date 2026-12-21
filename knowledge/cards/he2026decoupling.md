# He and colleagues on separating wear and operating conditions

- **Reference** J. He, X. Meng, J. Guo, F. Li, J. Zhao, X. Jin and Y. Liu (2026). Cross-condition tool wear prediction via feature decoupling and domain-adaptive representation learning. *Mechanical Systems and Signal Processing* 259, 114783. [DOI](https://doi.org/10.1016/j.ymssp.2026.114783).
- **Access** ABSTRACT-ONLY, [publisher abstract](https://www.sciencedirect.com/science/article/abs/pii/S0888327026009404). See [C141](../CLAIMS.md).
- **Process** Turning and milling. Cross-condition modelling on two datasets.

## Setup and method

The authors use multimodal data from Jilin University for turning and NASA for milling. The two processes must be interpreted separately. A multimodal adversarial autoencoder separates information about tool degradation from operating conditions. The prediction model aligns wear features using contrastive learning across domains (abstract).

## Evaluation and relevance

**Relevance 3/3.** Separating wear from settings is established prior work. Test the added value of observing the same edge at two speeds during training. Compare real and shuffled pairs on identical held-out inserts. Count any use of target-speed data during training as adaptation.

**Leakage risk UNKNOWN.** Access to held-condition signals during fitting, tool separation, sensor timing, Vc, f, ap, wear definition, sample counts and per-insert errors are UNKNOWN from the abstract. Obtain the full article and any split lists before comparing performance.
