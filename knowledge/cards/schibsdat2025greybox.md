# Schibsdat et al. (2025) · Two views of the turning flank

Sebastian Schibsdat, Ya-Jing Wu, Martin Keunecke, Sarah Baron, Daniel Höche, Jens-Peter Zemke, Sebastian Götschel, Christoph Herrmann and Jan Hendrik Dege. *A novel data concept for cutting processes through comprehensive experimental setup enabling grey-box models*. Wear 582–583, 206348. [DOI](https://doi.org/10.1016/j.wear.2025.206348) · [University full text](https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/8190d8a8-820e-450e-9120-4b56eaf2ecc9/content)

**Access** FULLTEXT, selected methods and results, including a visual check of pp. 6 and 9. Primary longitudinal turning setup and signal analysis. The earlier experiments have different keys and material from the proposed C45 panel.

## Experiment and labels

- The MD5S lathe used a CNMG160608-MM5 insert with a TiAlN coating. The workpiece was flattened for interrupted access to the pyrometer. The two dry X5-CrNi18-10 tests had Vc of 170 and 130 m/min, f of 0.35 and 0.25 mm/rev respectively, both at ap of 1.6 mm. Two tools, seven 30 s cutting cycles per experiment. Workpiece hardness UNKNOWN. See pp. 4–5, Fig. 14, Table 3, §§4 and 5.1.
- Section 2.2.4, pp. 5–6, describes microscopy with the tool in its holder. Indexed camera angles, focus variation and multi-light acquisition aid imaging. The extra 100× flank view helps locate the original edge in the worn state (C40). The paper describes a manual assessment by region and reports both tests ending at 210 s (§4). The design allows VBmax of 0.300 mm, breakage or changed chip formation as endpoints (p. 2).
- Separate the semantic image labels from a geometric wear trace. Their wear region includes adhered material (p. 9, C41). Do not transfer the policy automatically to a different release's masks.

## Signals and evaluation

- Force from a 9257B and acceleration from a W356A03 NC were acquired at 51.2 kHz. Other channels included AE, a two-colour pyrometer and scattered light (§§2.2–2.3). Section 5.1 describes rotation-based segmentation of steady force and acceleration into six-channel snippets of length 256. Section 5 studies autoencoder reconstructions and latent structure. An insert-held-out VB error and uncertainty interval are UNKNOWN.
- **High dependence risk for a transfer claim.** They describe nonoverlapping validation/test snippets relative to training and normalization across samples (§5.1). Different snippets still share tools and cycles. Two conditions change feed and speed together. Treat the experiment as setup evidence. A common-speed acquisition advantage cannot be inferred from it.
- [Predecessor public data](https://doi.org/10.15480/882.15882). Code availability UNKNOWN. The current CT017 study uses [another release](schibsdat2026extradrey.md).

## Relevance

**3/3.** Cross-magnification viewing is prior practice. A useful open check is whether the *interior texture* predicts a common *outer silhouette* after excluding the bar and edge from the matches. Image scale consistency alone leaves the physical datum, adhesion and measurement uncertainty open.
