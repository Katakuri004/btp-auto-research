# Thermal history, contact state and the paired turning probe

**Exploratory evidence review, 10 December 2026.** This note supports the proposed paired reference-speed experiment. It separates mechanical settling, thermal/contact state, and irreversible geometric wear. The operating window, thermal settling time, quantitative effect size and minimum inspection precision are **UNKNOWN** until a pilot for the selected tool–stock–coolant combination.

## The mechanism worth testing

One insert can present virtually the same optically measured flank wear width, $V_B$, before and after a speed change and a different acceleration signal. The second probe changes cutting power and may start with heat or an adhesion state left by the first probe. It can also remove or deposit built-up material, changing effective edge geometry. This provides a competing explanation for an apparent reference-speed gain. **Balance order and measure the delay, then check whether a same-speed observation changes when the preceding thermal history changes.**

A useful interpretation chain is:

| Mechanism | Expected observation if relevant | Low-cost test |
|---|---|---|
| Production speed history changes edge morphology through accumulated work and heating | Residual error at the common observation speed differs by production cohort, even over overlapping optical $V_B$ | Photograph the same flank and rake regions with fixed scale and lighting. Classify visible uniform land, local notch/chip, or suspected adhesion. Inspect patterns at common wear widths without removing difficult trajectories after seeing the error. |
| Probe speed alters instantaneous mechanical excitation and chip contact | A/B acceleration differences persist across order, delay and early/late subwindows | Match geometry and sampled steady revolutions. Retain actual RPM and contact timing. Interpret this as evidence of a repeatable **protocol** effect. |
| Starting state depends on time since the preceding cut, coolant dwell, or the other probe | Same-speed measurements shift with interval or elapsed time after engagement while $V_B$ is acceptably unchanged | At an optically stable pilot checkpoint compare A/A or B/B repeats with two prespecified intervals on equivalent lands, balancing order across feasible replicates. Where different dwell entails a different nozzle-exposure regime, log it explicitly. This tests carryover sensitivity and does not identify temperature. |
| Probing perturbs the wear trajectory | Changes in flank width, morphology or chip state across the pair exceed metrology repeatability | Use a separate bracketed wear-check block if imaging requires withdrawing, cooling or remounting the insert. Keep the operational timing test undisturbed. Compare accumulated probe time and material with production exposure, since tiny per-visit changes can accumulate. |

## Scales and assumptions

For external turning at measured diameter $D$ (mm), rotational speed $n$ (rev/min), and feed $f$ (mm/rev),

$$
V_c = \frac{\pi D n}{1000}\quad(\mathrm{m/min}),\qquad
\ell_{\mathrm{axial}}=N f,\qquad
\ell_{\mathrm{tangential}}\approx\frac{N\pi D}{1000}\quad(\mathrm{m}),\qquad
t_{\mathrm{engaged}}=\frac{60N}{n}\quad(\mathrm{s}).
$$

These relations assume constant speed and diameter over $N$ engaged revolutions and negligible axial contribution to sliding distance. Equal numbers of engaged revolutions at like diameter and feed approximately equalize stock engagement. Different speeds give different wall times, loading rates and thermal boundary histories. Preserve the equal-revolution primary comparison. An exploratory common-seconds comparison is feasible only if sufficient valid signal remains in both passes. Keep observation-window time, total engagement time and added cycle time distinct.

The dominant tangential mechanical power is $P_c \approx F_c V_c/60$ (W for $F_c$ in N and $V_c$ in m/min), neglecting the feed-axis power. Deformation upstream and tool–chip/tool–work contact can generate heat. The amount conducted into the insert depends on where it is generated, contact conditions, coating and coolant. $F_c$ is unmeasured in the core proposal. This expression explains the physics and is not a measured heat input or an additional model feature.

For intuition only, linearize a local or lumped temperature excess $\theta=T-T_{\mathrm{ambient}}$ as
$$
C_{\mathrm{eff}}\frac{d\theta}{dt}
=\dot Q_{\mathrm{in}}-\!G_{\mathrm{eff}}\theta .
$$
Here $C_{\mathrm{eff}}$ has units J/K, $G_{\mathrm{eff}}$ W/K and $\dot Q_{\mathrm{in}}$ W. For constant inputs, the initial-temperature difference decays on a time scale $\tau=C_{\mathrm{eff}}/G_{\mathrm{eff}}$. Between cuts both the heat input and effective losses may change. Because a spatially distributed cutting edge and holder need not share one thermal time scale, neither $\theta$ nor $\tau$ can be estimated from vibration in this protocol. The model motivates logging elapsed times rather than assuming that a steady RPM threshold resets thermal state.

## Primary sources and claim boundaries

| Source and access read | Specific paper location and supported statement | Application and limits |
|---|---|---|
| Kesriklioglu, Morrow & Pfefferkorn (2018), *Tool–Chip Interface Temperature Measurement in Interrupted and Continuous Oblique Cutting*, ASME Journal of Manufacturing Science and Engineering, 140(5), 051013. Full text on author's university service. [DOI](https://doi.org/10.1115/1.4038140) | Results, Fig. 10 and Conclusions. During oblique turning of AISI 12L14, an embedded thin-film sensor measured a temperature rise as interrupted engagement shifted to continuous engagement at the same cutting settings. The cycle in Fig. 10 had yet to reach steady temperature. | Direct evidence that engagement history matters. Rib cuts and alloy differ from our planned probes. Use no temperature rise magnitude or settling-time transfer. |
| Liu, Meurer & Bergs (2024), *Modeling and Monitoring of the Tool Temperature During Continuous and Interrupted Turning with Cutting Fluid*, Metals 14(11), 1292. Publisher full text. [DOI](https://doi.org/10.3390/met14111292) | §§2.2–2.3, §3.1, §4 around Fig. 20. Embedded insert thermocouples measured temperature in AISI 1045 longitudinal turning. At different depths, interrupted wet cuts showed different swings in measured temperature over cutting and non-cutting portions. The authors derived heat transfer quantities from numerical models. | Control coolant state and note dwell. Continuous and interrupted wet tests used different fluid pressures and fixture geometries, so this comparison cannot isolate the effect of interruption alone. |
| Akbar, Mativenga & Sheikh (2008), *An evaluation of heat partition in the high-speed turning of AISI/SAE 4140 steel with uncoated and TiN-coated tools*, Proc. IMechE Part B 222(7), 759–771. Manchester repository full text. [DOI](https://doi.org/10.1243/09544054JEM1072) | Abstract, Fig. 11 and Conclusions. Rake-face temperature measurements calibrated an inverse FE model. Estimated tool heat fraction varied with cutting speed and coating. | Keep insert grade and coating fixed. Heat partition is model-inferred here. Avoid a universal fraction or a numerical temperature back-calculation for the new setup. |
| Ahmed et al. (2017), *Effect of Built-Up Edge Formation during Stable State of Wear in AISI 304 Stainless Steel on Machining Performance and Surface Integrity of the Machined Part*, Materials 10(11), 1230. Publisher full text. [DOI](https://doi.org/10.3390/ma10111230) | §§3.1 and 3.4, Figs. 6 and 11. SEM/EDS characterized adhered AISI 304 material and the study reported force fluctuations alongside growth and shedding of built-up edge during wet turning. | Photograph and flag suspected adhesion and chip morphology. Optical appearance alone cannot establish chemical composition or that an observed vibration fluctuation is caused by BUE. |
| Smithey, Kapoor & DeVor (2000), *Worn tool force model for three-dimensional cutting operations*, International Journal of Machine Tools and Manufacture 40(13), 1929–1950. University abstract. [DOI](https://doi.org/10.1016/S0890-6955(00)00017-1) | Abstract. The validated force model relates the additional force due to wear to amount and nature of flank wear for a given tool/workpiece combination. Their abstract reports independence from the conditions that originally produced the wear under their tested setup. | Treat morphology as a check on transfer and resist assuming a history penalty at equal wear. Their outcome is force, with no justification for an assumed equivalent result in accelerometry. |
| Abeni, Attanasio, Outeiro & Poulachon (2025), *A novel procedure to predict cumulative tool wear in turning based on experimental analysis*, Wear 560–561, 205607. University/publisher abstract. [DOI](https://doi.org/10.1016/j.wear.2024.205607) | Abstract. AISI 1045 flank wear was studied under changing cutting speed with other parameters held constant. | Variable-speed wear accumulation has precedent. Log cumulative production and probe exposure separately. A speed-switch wear law remains outside this experiment without model calibration. |

## Changes that fit the current proposal

1. **Timestamp wear and sensing separately.** Record last production disengagement, each approach/engagement/disengagement, actual RPM and the analyzed windows. Record A→B gap, coolant command and any deliberate pause, optical interruption or remounting. Use the same agreed warm-up and coolant handling. Include dwell in incremental time estimates when using it in deployment.
2. **Add a pilot falsifier with the current accelerometer.** Use same-speed repeats on equivalent and unused lands, compare two planned, feasible gaps and analyze predefined early and later subwindows. At each wear stage compare against ordinary same-speed variation and a chosen practical drift tolerance. Then freeze window, allowable gap and handling before the main measurements. Keep both A/B orders represented at comparable wear stages. If the effect depends on order or variation exceeds repeatability at either gap, amend the protocol or report the specific timing as part of the result.
3. **Preserve a realistic cycle in the main comparison.** Extensive fixed cooling can improve repeatability and increase acquisition cost. A bounded, repeatable timing envelope gives a defensible claim about the speed intervention as operated. A/B balancing alone does not prove equal thermal states. Optional holder temperature is a proxy and belongs in a pilot diagnostic, not a prerequisite or substitute for optical flank wear.
4. **Use morphology for interpretation.** Record the appearance of the cutting edge and optionally a labeled sample or photograph of each probe chip in pilot. A probe that changes chip class or visibly sheds deposits challenges the interpretation of one common wear label. Define exclusion/safety reasons before the main runs, and report attrition by order and speed.

## Search run

Ranked web results are counts of displayed links per query, not database-wide counts. The source table reflects focused full-text or abstract screening. The original Usui wear law, temperature-estimation hardware papers, and additional abrasion/coating studies are further reading. Milling and other non-turning results were outside the present experiment. No matched-speed thermal trial has been conducted for this proposal.

| Exact query, 10 December 2026 | Displayed links |
|---|---:|
| `orthogonal turning cutting tool temperature speed transient laser infrared tool chip insert thermocouple thermal time constant turning Karpat Ozel primary experimental heat partition cutting speed flank wear` | 16 |
| `turning cutting temperature transient temperature tool holder during interrupted continuous machining temperature heating cooling H13 carbide measured time cutting speed primary article` | 18 |
| `longitudinal turning cutting speed thermal history wear AISI 1045 cumulative flank wear Abeni Attanasio 205607 variable cutting speed primary full text` | 19 |
| `orthogonal cutting heat partition tool chip workpiece experimental Abukhshim Mativenga Sheikh 2005 4140 heat partition cutting tool temperature` | 17 |
| `turning built-up edge cutting speed AISI 1045 adhesion flank wear measured turning cutting temperature chip segmentation primary experimental SEM` | 16 |
| `turning flank wear coating abrasion diffusion oxidation microscopy AISI 1045 carbide thermal wear mechanisms primary tool wear speed built up edge steel longitudinal turning` | 15 |
| `turning cooled tool dwell time between cuts variable speed thermal transient insert temperature previous cut dwell heat memory spindle speed step turning embedded thermocouple AISI 1045 tool wear` | 16 |
| `continuous and interrupted orthogonal cutting temperature response thin film thermocouple Kesriklioglu Pfefferkorn 2018 doi tool substrate interface turning` | 17 |
| `Abeni Attanasio Outeiro Poulachon 10.1016/j.wear.2024.205607 open pdf wear history chronological cumulative cutting speed` | 18 |
| `Matsumura Usui tool flank wear turning wear rate contact stress sliding velocity temperature carbide DOI original Usui 1984 1978 analytical prediction cutting tool wear` | 19 |
| `turning built-up edge low cutting speed accumulated adhesion wear alloy steel 1045 tool microscopy Oliaei Karpat force adhesion measurement primary` | 17 |
| `cutting forces worn tool flank wear tool forces stresses temperature distributions Waldorf DeVor Kapoor flank wear ploughing Wyen Wegener turning experiments` | 20 |
| `"Analysis of the effect of built-up edge" turning AISI friction physical primary tool wear optical` | 18 |
| `"10.1016/j.wear.2024.205607" repository pdf cumulative tool wear ZENODO` | 6 |
