# pusmajurado2026fewshot

- **Full reference:** Manuel Inocencio Pusma Jurado et al. (2026), *Physics-Informed Few-Shot Flank-Wear Prediction from Sparse Inspections in Swiss-Type Turning of Stainless Steel*, Machines. [Publisher](https://doi.org/10.3390/machines14111378)
- **Access:** FULLTEXT, publisher HTML, §§2, 3.1–3.2 and 4.1–4.3, Tables 1 and 3 and Figure 5.
- **Process and type:** Swiss-type turning, experimental study.

## Setup and data

- Stainless steel 1.4571 and coated-carbide inserts. Speed, feed and cooling form a 3 × 3 × 2 design with one test per condition (Abstract, §2, Table 1).
- Microscopy measured maximum flank wear, VBmax. The vibration regression benchmark included 92 measured labels across 17 tools (§3.1, Fig. 5).
- Axial and radial vibration features were computed per part. Exact sensor model and acquisition settings are UNKNOWN in this card.

## Method and evaluation

- The study compared multiple regressors and PLS on absolute and first-part-relative vibration indicators. Scaling and tuning used training tools, with leave-one-tool-out evaluation (§3.1, C03).
- The reported out-of-sample R² for the first-part-relative PLS model was −0.11 (§4.2 and Fig. 5, C04). The authors also tested few-shot forecasting from early optical inspections, a separate prediction task (§§3.2, 4.3).
- **Leakage risk:** Low for the outer tool split as reported. One trial per planned condition limits separation of condition and edge effects.
- **Availability:** [Author project and source code](https://github.com/sudomanuel/few-shot-flank-wear-prediction).

## Assessment

Closest turning comparator for first-part normalization and for the difficulty of unseen-tool vibration regression. The candidate study uses an additional common-setting pass and tests its value against vibration acquired during ordinary cuts and against elapsed cutting time.

## What did the uncertainty bands cover?

Rechecked the [open article](https://www.mdpi.com/2075-1702/14/11/1378) on 22 December 2026. In §3.5 the authors distinguish residuals at repeated inspections from independent tool histories. They report empirical marginal coverage by forecast horizon (one, two to three and four or more inspections ahead). See also Fig. 8 and [C163–164](../CLAIMS.md). Finite bands covered 90–95% empirically and were 76–130 µm wide (abstract). These are forecasts of VBmax after early inspections. [Our interval test](../../experiments/insert-interval-coverage/runs/2026-12-22-01-bands/REPORT.md) instead asks whether every scheduled width for a new insert lies in the band. A per-inspection percentage cannot answer that question.
