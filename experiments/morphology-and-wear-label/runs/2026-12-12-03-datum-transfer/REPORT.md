# The initial edge could not be transferred by direct texture matching

## Scope and provenance

**No complete route at any of 11 checkpoints.** This follow-up uses the same [ExtraDrey](https://doi.org/10.15480/882.17237) CT017 edge as the [outline check](../2026-12-12-02-flank-alignment/REPORT.md). It tests placement of a reference in image coordinates. It makes no measurements of wear. H denotes 150× and L denotes 100×. The reference points come from H at 0 s.

## Method and quality checks

Preflight returned `ca4803a079fc44c3a96071acddc8a01a7ee14eb4`. Run `python knowledge/reviews/ct017_datum_transfer.py data/public/extradrey-v1/CT017_1.tar.part` with Python 3.12.10, NumPy 2.5.5 and opencv-python-headless 5.1.0.95. After a session change the initial duration was unavailable. A 90.41 s rerun reproduced every observation line. See the [frozen design](plan.json) and [link diagnostics](transfer.json).

Two routes project 13 initial points onto the same L frame at time t. The first follows H0 → Ht → Lt. The second follows H0 → L0 → Lt. An additional path substitutes H(t−30) for Ht. All require usable links before comparing coordinates. The registered error cutoff was eight L pixels. A 16-pixel shift on one path was planned to check the scoring calculation for passing comparisons.

## Results

All required images decoded, their bar checks passed and the initial anchor set was complete. Of 46 fitted links, 25 met the link requirements. Each of the eleven target times lost at least one required link in both comparisons.

| Link | Usable | Observation |
|---|---:|---|
| H0 → L0 | 1/1 | Setup bridge |
| H0 → Ht | 0/11 | No supported initial-to-target fit |
| L0 → Lt | 1/11 | Only 120 s |
| H0 → H30 | 1/1 | Earlier intermediate for 60 s, which lacked L0 → L60 |
| Ht → Lt | 11/11 | Same filename time |
| H(t−30) → Lt | 11/11 | Deliberately different filename times |

The 120 s earlier route needs H0 → H90, which failed. There were **zero same-time passes and zero earlier passes**. The conditional earlier pass fraction has denominator zero. All endpoint distances, their percentiles and the displacement check on qualifying paths are unavailable. No distance was imputed.

**Exploratory observation.** The direct cross-magnification matches had 535–830 unique rounded source inliers for equal times and 75–168 for preceding times. All those links met the geometry rule despite the offset. The separated ranges were noticed after the run. They motivate a prospective pairing check on fresh edges. They cannot identify the physical timestamp of a workbook label.

## Decision and next action

**Negative · retest.** Zero of eleven falls within the frozen rejection rule. Retire this direct transfer from the initial frame for CT017. The failed overlap prevents a conclusion about the specificity of the complete route. The link counts cannot distinguish material change, focus, framing and illumination. Give the pilot an indexed datum outside the changing wear zone and an independently logged image-to-visit key. Validate reference stability with no-cut repeats before reporting VB.
