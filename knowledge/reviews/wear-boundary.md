# Can deposited metal change what we call tool wear?

**13 December 2026 · M05 · Exploratory evidence review for the pilot**

**The size and direction of the effect on our mean flank width are UNKNOWN.** Several turning studies show the same tool before and after removal of adhered metal. None of the inspected comparisons supplies a transferable change in average width across the same fixed stations with an independent check of the exposed boundary. A layer can remain even after treatment. We propose recording visibility at each station before looking at prediction errors.

[Supervisor decision sheet](../../docs/measurement-decision.md) · [Pilot procedure](../../docs/pilot-protocol.md#read-a-fixed-zone-under-blind-ids) · [Search and citation trail](../search-log.md) · [Verified claims](../CLAIMS.md)

## Two effects can look alike

A cutting edge can carry material from the workpiece. That material may alter the contact acting on the tool during cutting, or it may hide part of the wear land in a photograph. The proposed vibration experiment could be sensitive to either effect. A reader who sees a dark patch cannot determine its composition from colour alone.

```mermaid
flowchart TD
    A["Production history and material lot"] --> B["Worn edge with possible deposits"]
    B --> C["Contact changes during the cut"]
    B --> D["Part of the flank boundary may be hidden"]
    C --> E["Vibration may change"]
    D --> F{"All fixed stations readable?"}
    F -->|Yes| G["Keep the profile, mean and separate deposit flag"]
    F -->|No| H["Keep the image, reason and visit. Leave mean blank"]
    E --> I["Compare paired errors on common eligible visits"]
    G --> I
    H --> J["Count missing labels by speed and order"]
    I --> K["Report accuracy together with usable coverage"]
    J --> K
```

The arrows are possibilities to distinguish. [Kümmel et al.](../cards/kummel2013turning.md) observed multiple damage types and adhesion in turning (C26). [Ahmed et al.](../cards/ahmed2017edge.md) associated build-up changes with force changes under a particular wet AISI 304 condition (C61–62). Whether the accelerometer responds in our setup is open.

[Ahmed et al.](../cards/ahmed2019acoustic.md) investigated deposit height using force and acoustic emission in dry turning (C73–74). The [wavelet study](../cards/seidahmed2020wavelet.md) explicitly addresses separation of build-up and wear signals (C75–76). Only the university abstracts were accessible in this round. Independent inserts, overlap between articles and the timing of their reference measurements remain UNKNOWN. Force and acoustic emission cannot establish what our accelerometer will detect.

## What the comparisons actually measure

| Evidence | What the authors compared | What we can use |
|---|---|---|
| [Daicu and Oancea](../cards/daicu2022methodology.md), turning (C27, C34) | Defined flank zone and repeat optical readings. Local and average disagreement differed. | Keep the station profile and fix its position. Repeated agreement can miss a common bias. |
| [Schibsdat et al.](../cards/schibsdat2025greybox.md), turning (C40–41) | Their image annotation included adhesion. A manual assessment was separate. | A mask can mean “affected area”. Recover the label definition before reusing any mask for width. |
| [Lazar et al.](../cards/lazar2024registration.md), separate processes (C09, C33) | The turning comparison used maximum width with adhesion. Average width under progressive chipping came from milling. | Check the original edge position and the far boundary separately. |
| [Hoier et al.](../cards/hoier2018topography.md), face turning (C65–66) | The same tool appears before and after removal of most adhered Alloy 718. One tabulated width and surface maps before and after filtering answer different questions. | Local detail can be obscured. The maps do not give two means. |
| [Seid Ahmed et al.](../cards/seidahmed2017volume.md), turning (C63–64) | Same-tool microscopy and composition checks, with before/after volumes for UNS S32750. | A change in volume cannot determine the mean width over our selected flank zone. |
| [Parsi et al.](../cards/parsi2020duplex.md), turning (C67–68) | Average-width life criterion and periodic optics during cutting. Treatment and paired microscopy followed the experiment. | Final images cannot calibrate each earlier visit. |
| [Hoier, Fig. 25](../cards/hoier2019transfer.md), longitudinal turning (C69–70) | An oxygen-rich layer persisted at the worn-to-unworn transition for one 316L source. The other source behaved differently. The monitored width was the maximum. | Record lot and treatment history. Require separate evidence that the boundary is exposed. |
| [Holst](../cards/holst2025segmentation.md), **milling only** (C71–72) | Mean absolute disagreement with manual **maximum** width was 0.030 mm before and 0.012 mm after manual cleaning. | Averaging prediction errors still leaves the target as a maximum. Neither value defines a turning tolerance. |

## Proposed measurement rule

1. **Fix the support.** Mark equally spaced stations on the unworn main flank zone. Measure normal to the original edge in the same plane. Lock the station map and required calibration and return checks before the pilot readings. Keep corner and notch observations separate.
2. **Keep two observations distinct.** Mark whether the boundary can be located and whether a deposit is suspected. A visible boundary with a suspect patch elsewhere can still supply a width. If the original edge, return check or any station fails, withhold the full-zone mean. Keep readable values and the failure reason. Dropping a hidden station changes what the mean describes.
3. **Preserve timing.** Image immediately before the pair. Never clean between A and B. A post-pair check measures a later state. It cannot fill a missing pre-pair value. Use the same eligible visits for every predictor.
4. **Check selection.** Count all scheduled pre-images, acquired images, complete profiles and paired signals separately for each held speed, order and insert. Show missing reasons. Report gains on fully readable profiles and repeat on the prespecified subset without suspected deposits, giving both denominators. If the result changes, report that dependency. An unseen boundary supplies no measured wear stage.

## When a physical test would become informative

The [queued question](../../experiments/deposit-boundary/hypothesis.json) is whether deposit-suspect but readable profiles disagree more with an independent reference than comparable clear profiles. The study would need separate retired turning inserts, permission to examine them, a calibrated common coordinate system and a method capable of locating the actual boundary. A composition map can support identification of material. The shape of the lost tool surface requires its own traceable reference.

For design review, propose matched repeats on each unchanged edge to quantify ordinary reading and repositioning variation. Blind the as-found readers to reference findings. Match the reference to the same stations, record unresolved patches and check that any preparation preserved tool geometry. Compare absolute discrepancy in the full-zone mean against the reference, keep the signed discrepancy and report visibility losses separately. Match wear range and material lot across groups. Use the insert as the independent unit. Freeze a meaningful excess discrepancy, minimum coverage, uncertainty rule and independent sample size before execution.

An excess beyond that margin with adequate reference quality would support stricter optical screening. A bound below the margin would weaken the practical concern for those readable profiles. A missing reference, poor coverage or an interval crossing the margin leaves the question open. No local preparation procedure or lathe test is authorized by this review.
