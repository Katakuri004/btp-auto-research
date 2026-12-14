# Kamratowski et al. · Measuring the widest part of a wear mask

M. Kamratowski, B. Leal Andrade, M. Davidovic, C. Westphal, G. Sardi Venter and T. Bergs (2026). *Computer Vision-Based Quantification of Wear on CNN-Generated Masks of Gear Cutting Tools*. Procedia CIRP 139, 298–303. [DOI](https://doi.org/10.1016/j.procir.2025.08.191) · [Fraunhofer open paper](https://publica-rest.fraunhofer.de/server/api/core/bitstreams/7ab62881-8933-419a-b57e-8c870d955773/content). FULLTEXT. Crossref and the issue give 2026. Conference and copyright are dated 2025.

## Setup and method

**Gear cutting only.** Section 4 describes 522 KEYENCE microscope images at five magnifications from 30× to 200× covering different edges, substrates and coatings. Cutting conditions, coolant, distinct tool count and raw image access UNKNOWN here. The authors filtered the images and reduced 1600 × 1200 pixels to 320 × 320. They used a previously developed neural network and compared two mask cleanup methods including fixed and Otsu thresholds (§§4–5). Section 6 and Fig. 5 give each column the length of its longest connected vertical run and scale the largest length to obtain maximum wear width. Orientation and the identified boundary are essential.

## Evaluation and limits

Against manual measurements, reported mean absolute differences in maximum width were 26.6 µm on 300 hobbing images, 41.75 µm on 43 bevel gear cutting images and 37.06 µm on 179 skiving images (comparison after Fig. 5, abstract). The hobbing confidence interval printed in the text excludes the stated mean. Do not propagate that interval.

**Leakage risk UNKNOWN.** No independent parent-tool split was verified for this use. The comparison measures agreement with readers. A complete pixel scan still depends on resolution, segmentation and scale. These numbers cannot set the uncertainty of a turning microscope. Relevance 2/3 as a dense measurement comparator for q-0003. See C111–C112.
