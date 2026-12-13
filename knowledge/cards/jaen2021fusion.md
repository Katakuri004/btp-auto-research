# jaen2021fusion

Jaen-Cuellar, Arturo Yosimar and Osornio-Ríos, Roque Alfredo and Trejo-Hernández, Miguel and Zamudio-Ramírez, Israel and Díaz-Saldaña, Geovanni and Pacheco-Guerrero, José Pablo and Antonino-Daviu, Jose Alfonso (2021), *System for Tool-Wear Condition Monitoring in CNC Machines under Variations of Cutting Parameter Based on Fusion Stray Flux-Current Processing*. Sensors 21(24), 8431. [DOI](https://doi.org/10.3390/s21248431)

**FULLTEXT** · Primary CNC turning experiment. [Publisher article](https://www.mdpi.com/1424-8220/21/24/8431), §§2.3, 4–5 and Tables 2–3.

## Setup

- Fanuc Oi Mate lathe, spindle current clamp and three stray-flux channels, 5 kHz acquisition (§4.1). Section 4.2 refers to aluminium 6061 parameter ranges. Confirm stock condition before transfer. Cooling, hardness and holder are UNKNOWN here.
- Six coated carbide TCMT 16T308 MP LCP 25T inserts in two groups of three. One group covers Vc 60–100 m/min at f 0.16 mm/rev. The other covers f 0.08–0.24 mm/rev at Vc 100 m/min. Both use ap 1.25 mm. Each group has one new, one medium and one excessive-wear insert (§4.2, Fig. 8 and Tables 2–3). The image reference uses worn area in mm² (§2.3). C86.

## Evaluation

The comparison concerns current and stray-flux features, dimensionality reduction and a neural classifier. Section 4.3 describes 1,024-sample windows, 400 values per class over five settings and a random 370/30 training and validation allocation (C87). Within a setting sweep each class corresponds to one physical insert. Holding out windows therefore allows insert identity to persist. The order of fitting supervised transformations relative to splitting also needs checking.

Use this as sensing and split-design evidence. The window counts cannot establish accuracy on new inserts, continuous width in mm, or incremental benefit over exposure. Idle matching and publicly reusable raw data remain UNKNOWN.
