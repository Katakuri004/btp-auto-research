# Review of the two-column bachelor's proposal

**28 December 2026** · [PDF](../../output/pdf/CNC-TURNING-PROPOSAL-V4.pdf) · [editable sources](../../docs/bachelors-proposal-v4/README.md) · [independent numerical checks](../../docs/bachelors-proposal-v4/evidence.py)

The user supplied the section order, group, five students with roll numbers and supervisor. No institution was supplied. The PDF uses two-column engineering preprint typography, with MLA-style citations and Works Cited. The previous paper remains under its own path. No team member has yet measured a treated specimen in this study.

## Response to the review

| Concern | What the reader will find |
|---|---|
| Abstract length and scope | One 150-word abstract, one research question and one explicitly simulated example on p. 1. The contents link to all headings. |
| No primary question the pilot can answer | §§4–6 define the proportion of enrolled deposit-bearing corners yielding a complete, repeatable pair. Clear worn controls estimate treatment drift. Unused corners screen for damage. The old technical plan remains separate. |
| Circular hypotheses and novelty ratings | §4.2 predicts larger absolute changes for boundary contact at comparable area and starting width. A negative or untestable comparison is allowed. The equal-area construction is a demonstration only. The study offers a local estimate of paired measurement yield. No journal rankings, self-scores or universal priority claims. |
| Insufficient real-world evidence | §7.1 measures support on three actual public image histories with 49 comparisons. These are successive cutting visits. The §8 lab plan specifies the real paired data still needed. |
| Single landmark | §6.3 calls for withheld targets across all eleven positions, grid and worn-insert tests, three remounts and both directions of displacement. §6.6 adds an untreated within-corner comparison. |
| Literature, standards and chemistry | §§2–3 credit terminal remeasurement in turning, handle end milling separately and condition any acid candidate on material-specific qualification. See C64–72, C208, C210–211, C213, C216–222 and C227–232 in [CLAIMS](../CLAIMS.md). No etching recipe is approved. |
| Figures, legibility and shop-floor logic | Replaced dense composites with the licensed published Fig. 1, one full-width vector chart and five tables. The former Figures 3–5, 9–10 and 12–14 have no embedded version labels in this edition. No model decision tree or permission to bypass inspection. |
| Classifier metrics | Table 4 compares AUC with AUC and sensitivity with sensitivity at threshold 0.50. The model is exploratory. |
| Laboratory next steps | Table 5 and §8 give a 16-week schedule, outputs, controls, failure responses and the conditions for a separate validation study. |

## Numerical audit

Run `python docs/bachelors-proposal-v4/evidence.py` from a full checkout with Matplotlib installed. It reads the original result files and checks the following values before redrawing Fig. 2. It does not regenerate the original simulations or collect physical observations.

| Source | Checked use |
|---|---|
| [E04](../../v3/experiments/e04_registration/results/diagnosis.json) and [support rule](../../v3/experiments/e04_registration/common.py) | The original-to-later comparisons pass on 1/14, 6/15 and 0/20 attempts. Each has a minimum of 12 inliers and a 600 by 200 pixel span requirement. |
| [E06](../../v3/experiments/e05_e07_vision/results/e06_segmentation.json) | One missing simulated notch gives IoU 0.979 and mean and maximum errors of −3.19 and −85 µm. |
| [E09](../../v3/experiments/e08_e09_e14_sim/results/e09_morphology_sensitivity.json) | Eleven-point errors and balanced synthetic mixture, signed mean −0.098 µm, mean absolute 22.707 µm, 2,343/3,000 above 15 µm. The mix is imposed. |
| [E02](../../v3/stats/results/e02_sample_size.json) | Planning half-widths 19.90 and 6.83 µm. At equal n, 87,912 / 51,282 = 1.714 and 51,282 / 36,630 = 1.400. The independent remount-only comparison 87,912 / 58,608 = 1.500 cannot be multiplied by 1.714. |
| [E03](../../v3/uncertainty/REPORT.md) | Expanded paired uncertainties 11.94 and 13.26 µm for three and two remounts under a uniform ±5 µm assumption. Local error remains to be measured. |
| [E13](../../v3/experiments/e13_cleaning_rule/results/e13_cleaning_rule.json) and [sizing method](../../v3/stats/sample_size.py) | AUC 0.9629 to 0.9246, sensitivity 0.8205 to 0.4779. Three parameters, prevalence 0.35 and C=0.80 give 95 for shrinkage, 71 for optimism and 350 for precision of prevalence. The 1.60 factor gives 152 or 560 depending on the goal. |

## Source access and limits

- [Bertolini](../cards/bertolini2023uvat.md) was checked against the indexed Padua PDF, including terminal etching in §2.3. [Holst](../cards/holst2025segmentation.md) explicitly names the fundamental milling alloy in §§4.2–4.3 and 6.1.3. Section 4 distinguishes other materials in the larger image collection.
- [Bushlya](../cards/bushlya2024ageing.md) remains abstract-only. The publisher presented a human check, the open university record linked to the publisher and the accessible APIs supplied metadata only. Do not use the unverified Fig. 6b observation. A supplied copy would resolve this check.
- The [data registry](../../v3/data/dataset_registry.csv) distinguishes six examined public sets from restricted or otherwise unavailable records. No full-coverage literature or dataset search is claimed.
- The working tolerance, alignment target, 75% feasibility threshold, sampling criteria and access arrangements all require local approval before physical work. The human-owned research brief and historical results are unchanged.

## Reproduction

The extracted ZIP produced matching layout text and identical rendered images on all six pages at a long-edge resolution of 1040 pixels with pdfLaTeX and Biber on Windows. The final compiler logs contain no warnings, overflows, underfull lines or unresolved citations. Both editions are stored separately.

## Bibliography metadata check (2026-12-28)

Checked 17 entries. MISMATCH 5, OK 12

The [main report](ref-check.md) records the manual checks for the five exceptions. These are identity checks. They do not confer full-text status.

| Key | Status | Details | Registry DOI | Registry |
|---|---|---|---|---|
| hoier2019transfer | MISMATCH | title similarity 0.64; year 2019, registry: 1997; first author hoier, registry: missing | 10.1016/s0026-0657(97)86709-4 | Crossref |
| iso3685_1993 | MISMATCH | title similarity 0.19; first author iso, registry: Kukla | 10.1093/oso/9780195075106.003.0006 | Crossref |
| iso8688_2_1989 | MISMATCH | title similarity 0.52; first author iso, registry: Lo Casto | 10.1016/0043-1648(89)90163-4 | Crossref |
| jcgm100_2008 | MISMATCH | first author metrology, registry: missing | 10.59161/jcgm100-2008e | Crossref |
| jcgm106_2012 | MISMATCH | first author metrology, registry: missing | 10.59161/jcgm106-2012 | Crossref |
| seidahmed2017volume | OK | - | 10.3390/coatings7080127 | Crossref |
| hoier2018topography | OK | - | 10.1016/j.procir.2018.08.239 | Crossref |
| holmberg2024alloy | OK | - | 10.1007/s00170-023-12727-w | Crossref |
| bushlya2024ageing | OK | - | 10.1016/j.cirp.2024.04.061 | Crossref |
| bertolini2023uvat | OK | - | 10.1016/j.wear.2023.204785 | Crossref |
| holst2025segmentation | OK | - | 10.18154/rwth-2025-01423 | DataCite |
| lazar2024registration | OK | - | 10.3390/s24237458 | Crossref |
| xiang2026optical | OK | - | 10.1007/s11740-026-01468-w | Crossref |
| lakens2017equivalence | OK | - | 10.1177/1948550617697177 | Crossref |
| riley2020_bmj | OK | - | 10.1136/bmj.m441 | Crossref |
| schibsdat2026extradrey | OK | - | 10.15480/882.17237 | DataCite |
| sutthiruangwong2003corrosion | OK | - | 10.1016/s0263-4368(03)00027-1 | Crossref |
