# Faster histories show more wear early. Later growth differs by edge.

## Scope and provenance

Can a larger final width at higher speed be explained in part by separation already present at the first shared landmark? This exploratory analysis reuses the [ExtraDrey workbook](https://doi.org/10.15480/882.17237) and a [previously inspected panel](../../../time-or-distance/runs/2026-12-12-01-held-speed/REPORT.md). The new outcome is change in maximum flank width at matched output. The earlier test predicted absolute widths on a held speed. These are the same public records.

The [plan](plan.json) fixes the workbook checksum via the reader. The [driver](../../../../knowledge/reviews/extradrey_equal_output.py) passed the 687-key, diameter, feed, timing and support checks. The selected C45 histories share SE004, C2839, CNMG160608-MM5, f = 0.25 mm/rev and ap = 1.6 mm. The 230 m/min histories share just one parent, excluded beforehand. All 70 observations at the two extremes passed. Counts are 21, 36, 6 and 7 in edge order below. Each of four parent IDs contributes one edge.

## Method and quality checks

At fixed feed and depth, nominal output Vc × f × ap × seconds / 60 fixes nominal travel. Each 30 s interval adds 26 or 60 cm³. The geometry sensitivity sums full annular volumes from the diameter, radial depth and listed axial travel. Both assume full engagement. Q assigns each width to the start and R to the end of its interval. R with nominal output is primary. Timing is unresolved. There is no direct stock weighing.

Use exact labels or adjacent linear interpolation without extrapolation. Bound each interpolated reading by the neighboring widths, conditional on no local overshoot. Subtract each early width from the same edge's later width. Subtract each slow increment from each fast increment. Cross-pairs share parents. All four pairs must agree under all four conventions after interval subtraction and an extra ±0.005 mm per reading. This gives ±0.020 mm on a growth contrast. The challenge illustrates sensitivity. It estimates neither sampling uncertainty nor instrument precision.

## Results

Maximum flank width in mm using nominal output and end times. Values below are rounded. [Full results](contrasts.json) give every point, bracket and pair.

| Edge | Vc (m/min) | At 120 cm³ | At 300 cm³ | Added over 180 cm³ |
|---|---:|---:|---:|---:|
| CT011_4 | 130 | 0.09514 | 0.14002 | 0.04488 |
| CT012_1 | 130 | 0.07246 | 0.08286 | 0.01040 |
| CT014_4 | 300 | 0.16358 | 0.19544 | 0.03186 |
| CT015_1 | 300 | 0.13763 | 0.21290 | 0.07527 |

Fast minus slow, in mm. Means weight parents equally within speed. The last column spans every cross-pair before the extra width challenge.

| Volume and clock | Mean early gap | Mean late gap | Mean growth gap | Growth envelope |
|---|---:|---:|---:|---:|
| nominal R | 0.06681 | 0.09273 | 0.02592 | -0.01685 to 0.06491 |
| nominal Q | 0.08211 | 0.11619 | 0.03408 | -0.01209 to 0.07880 |
| shell R | 0.06626 | 0.09184 | 0.02558 | -0.01685 to 0.07894 |
| shell Q | 0.08177 | 0.11482 | 0.03306 | -0.02444 to 0.10526 |

The smallest early and late level gaps across conventions and brackets are 0.02633 and 0.04395 mm. Even after subtracting 0.010 mm both remain positive. Growth is mixed even without the extra challenge. CT014_4 adds less than CT011_4 under all four point estimates (−0.01303 mm in the primary analysis). The other three point contrasts are positive under each convention. A positive average alone would hide this reversal.

## Decision and next action

**Inconclusive for consistently faster growth.** A wear difference is already present by the early landmark on these histories. Onset time, entry effects, parent variability, duration and frequency of interruptions remain unresolved. Maximum width can also move along an edge. No causal speed effect, running-in mechanism or common-speed observation benefit follows.

If independently approved, image fresh edges and revisit the same optical zone directly at common measured output landmarks. Count interruptions and preserve the first interval separately. Select feasible landmarks on pilot stock. Keep the proposed mean VB primary and record VBmax with its location separately. The [run record](result.json) gives provenance, resources and next action.
