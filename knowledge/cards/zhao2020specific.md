# zhao2020specific

Guoyong Zhao, Chunxiao Li, Yingzhou Tian, Junfeng Zhang and Guangxi Zhao (2020), *Prediction Model for Net Cutting Specific Energy in CNC Turning*. Transactions of Nanjing University of Aeronautics and Astronautics 37(3), 385–392. [Journal PDF](https://tnuaa.nuaa.edu.cn/njhkhten/article/pdf/202003005) · [DOI](https://doi.org/10.16356/j.1005-1120.2020.03.005)

**FULLTEXT** · Primary cylindrical turning experiments and empirical model. Title, byline, year, pages and identifier checked on p. 385. [DOI agency](https://doi.org/doiRA/10.16356/j.1005-1120.2020.03.005) is CNKI. Crossref and DataCite returned 404. Local PDF SHA-256 `54a7591f3648aa9ad83dde418138d9ea00ad81a69a53a65a9a883508ac4e8f98`. Do not distribute the paper with the repository.

## Equipment and measurement

- §3.1 and Tables 1–2 describe CKJ6163, AISI 1045 rod (50 mm diameter, 200 mm long), CNMG120408 4025 carbide, cutting fluid and WT1800 power analyzer. The 16 groups span ap 0.3–1.5 mm, f 0.15–0.30 mm/rev and 450–800 rev/min. Actual Vc per observation, independent insert count, hardness, clamping, sampling rate, wear instrument and repeatability are UNKNOWN here.
- The label averages before and after processing (§3.1). Treat this as group VB in mm. It is a different target from our pre-pair mean along a fixed zone. No decision threshold or raw signal split is used in this comparison.
- In Eqs. (1)–(6) the authors neglect no-load feed demand and subtract standby, unloaded spindle and pump power from the cutting-state machine reading. Divide by material removal rate to obtain J/mm³. A controller current or spindle-only channel would need its own model.

## Method and checks

Equation (11) on p. 389 predicts specific energy from ap, f, n and VB with a power law fitted to Table 2. The comparator in Eq. (10) omits VB. On the separate setting in Tables 3–4, ap = 0.9 mm, f = 0.23 mm/rev, n = 720 rev/min and VB = 0.1420 mm. Measured specific energy was 2.4637 J/mm³. Equations (10) and (11) give 2.8092 and 2.5860 J/mm³ in Table 4. See C77–79.

## Limits for this project

The authors supply wear to estimate energy. Inverting their formula to estimate wear is our proposed diagnostic. Using Table 2 to evaluate the fitted formula as if it were independent would reuse calibration outcomes. Only one additional group is available and insert reuse is UNKNOWN. No exposure-only comparison, continuous optical prediction on held-out tools or generalization to our lathe follows. Seek acquisition metadata and new validation inserts before considering a sensor claim.

## Secondary calculation

The [inverse test](../../experiments/energy-inversion/runs/2026-12-13-01-verification/REPORT.md) gave larger absolute wear error than the calibration median on the one separate setting (C93–94). Our diagnostic asks a different prediction question from the authors' energy fit.
