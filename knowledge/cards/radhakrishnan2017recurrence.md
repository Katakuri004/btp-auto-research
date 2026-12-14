# Radhakrishnan et al. · Force measurements and timed wear inspections

Srinivasan Radhakrishnan, Yung-Tsun Tina Lee and Sagar Kamarthi (2017). *Estimation of online tool wear in turning processes using recurrence quantification analysis (RQA)*. IEEE International Conference on Big Data, pp. 1755–1759. [DOI](https://doi.org/10.1109/BigData.2017.8258118) · [NIST full text](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=924678). FULLTEXT, §§III–IV and Figs. 3–4. Primary turning experiment. CNC control UNKNOWN.

## Setup and data

Section III describes a LeBlond 1610 lathe, AISI 6150, uncoated K68 SPG-422 inserts and a KSBR-164C holder. The material hardness changes with radius (§III.1). Cooling UNKNOWN. Vc = 30.48, 39.62 or 48.768 m/min, f spans 0.16256–0.39116 mm/rev and ap = 1.27 mm (§III.4). Test feeds cover only a subset.

A Kistler triaxial dynamometer beneath the tool post provided force at 3 kHz. Every 60 seconds the team paired a force sample with offline toolmaker microscopy. Their criterion involved average flank width of at least 0.45 mm (§III.2–3). This is their protocol only. Code, raw public files and repeat-reading uncertainty UNKNOWN.

## Method and validation

Features from main-force recurrence plots feed boosted regression. Section III.5 also discusses a neural comparator. Set 1 contains 168 observations on 15 tools and Set 2 has 95 observations on nine tools at settings covered by Set 1 (§III.4). Reported Set 2 RMSE is 0.0497 mm (§IV and Fig. 3). Individual trajectories are repeated measures, with no demonstrated transfer to an unseen speed or material.

**Leakage risk medium.** There are distinct reported tool sets. Model selection independence and grouped uncertainty are UNKNOWN. The target is wear at sample times. The true first time beyond a level is still unresolved between inspections. Relevance 3/3 for designing the evaluation clock. Do not convert estimation error to minutes of warning without event evidence. See C105–C106.
