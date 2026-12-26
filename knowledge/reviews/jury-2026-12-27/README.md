# Jury review of the CNC turning proposal

**Recommendation · Approve a feasibility pilot conditionally. Defer the full study.**

27 December 2026 · [Paper reviewed](https://github.com/Katakuri004/btp-auto-research/blob/ea3f25f154ca770dcc01d76ecb0ffd43190013e9/output/pdf/CNC-TURNING-PROPOSAL.pdf) · [Evidence audit and reproduction instructions](audit.md)

I would support this as a mechanical engineering BTP because it asks a measurable question about the surface we are actually inspecting. I would withhold approval for a 99-corner campaign until a small pilot establishes that the same portion of a worn flank can be relocated and that the treatment has an interpretable effect. The 36 computational records do not supply a single treated-corner observation.

## What is defensible?

| Claim | Jury assessment |
|---|---|
| Work material can obscure a flank and removal changes the observed surface. | Established background. [Seid Ahmed et al.](https://www.mdpi.com/2079-6412/7/8/127) compared volumes and surface images before and after treatment. [Hoier et al.](https://research.chalmers.se/publication/506873/file/506873_Fulltext.pdf#page=3) show a flank on both sides of treatment, with one width in Table 1. |
| Staged removal or microscopy verification is novel. | Weak. In CNC turning of alloy 718, [Holmberg et al.](https://link.springer.com/article/10.1007/s00170-023-12727-w) describe staged removal and microscopy in §2.5.4. Their reported endpoint in §3.1 is maximum flank wear. |
| Estimate the **signed difference between two successive changes in mean optical width** at the same stations on each corner, with controls for drift, residue and lost observations. | Credible, narrow BTP contribution. The closest comparisons checked do not report this entire measurement and analysis. The proposed contribution is an empirical estimate and its limits for one material and tool family. Priority remains open. |
| Recover true carbide loss, predict life, or develop a new AI method. | Unsupported by the design. The proposed images address an optical measurement on retired corners. The existing model study compares two ridge regressions on synthetic histories. |

**Publication potential is conditional.** The strongest paper would establish when a width reading is reliable enough to support a specified inspection decision. A tight bound below a pre-agreed tolerance could be useful even if the measured shift is small. A wide interval around zero resolves little. A commercial tool-life claim would require another design.

## Changes in priority order

### 1. Resolve what the primary measurement means · pp. 13–16

For readings as received, after first treatment and after repeat treatment, report both changes and their difference. The equation already in §VI.B is the central limitation.

```text
D = (W0 − W1) − (W1 − W2) = B + (a1 − a2) − 2r1 + r2
```

Here B is the initial optical contribution of adhered material, a denotes treatment effects unrelated to deposits, and r denotes residual contributions. **The same D can arise without any deposit effect.** For example, a hypothetical +8 µm D fits both B = +8 µm with all other terms zero, and B = 0 with a first-treatment surface change of +8 µm and no second change. A second treatment alone cannot distinguish these cases. Residual material after the first treatment carries twice the weight of the final residue. [Hoier's thesis](https://research.chalmers.se/publication/511696/file/511696_Fulltext.pdf#page=52) gives a reason to take residual transfer seriously.

- Replace “corrected difference” with **signed optical contrast**. Keep the first change visible as the direct answer to what the inspector would see after one treatment.
- Give initially clear corners the same sequence and define an acceptable control shift before measurement. Include a time-matched handling and remount repeat without removal. If feasible, randomly delay the first treatment for a subset to separate session drift from the first change. Neither check alone rules out damage specific to deposited corners.
- Predefine a subset for independent surface examination, including clear controls and difficult cases. Classify residual transfer, coating damage and uncertain surfaces separately. If those checks cannot distinguish them, report optical change only.

### 2. Define whose mean is being estimated · pp. 13, 15–16, 24

The objective covers **all eligible deposit-bearing corners**. Table VI makes complete maps primary. If thick deposits hide stations, readable corners could have a systematically different effect. A mixed model cannot resolve this simply by using available rows.

Make the complete-map mean the primary identifiable quantity, with the fraction of eligible corners it represents. Give bounds for all eligible corners using the approved limits already described in Appendix A. Alternatively retain the population-wide question and make those bounds primary. Report the numerator and denominator at intake, registration and reading. Keep a fixed station set for the primary estimate. Record which states lost each station. If the bounds change a decision relative to the practical margin, say the population conclusion is unresolved.

### 3. Give the project a mechanical test that can fail · pp. 14–16

A retired corner may have no pristine image. A good registration can align two pictures without locating the original cutting edge. Freeze the measurement zone, normal direction, landmarks, station spacing and acceptable residual error in µm. Establish whether an unused edge, a retained unworn segment or another datum can locate the reference. Test it on no-treatment remounts. The public image failure in R18–R21 makes this a pilot priority.

The proposed formula already separates a land boundary q from an estimated original edge p. Record both raw marks for every reader and station. After conversion to a common physical coordinate, **report their two signed contrasts separately**. If q is stable while p moves, the width result largely reflects reconstruction of the original edge. If q moves at previously covered stations while p and matched clear regions stay stable, deposit-related visibility becomes more plausible. Define covered stations from the initial view before examining any differences. Keep local chipping and depth-of-cut notches separate from the mean. Aggregate within corner before comparing inserts.

### 4. Make feasibility and precision decisions explicit · pp. 13–16, 22–24

- Name the actual workpiece, tool grade and coating, job source, expected eligible corners per insert, microscope, fixture, readers, laboratory approval and treatment route. Verify the applicable sections of the [ISO 3685 standard](https://www.iso.org/standard/9151.html) with the institution. Its public description alone cannot support a compliance statement.
- Agree a practically consequential allowance in mm with the supervisor before looking at treatment results. Define the maximum registration drift, control movement, loss of maps and residual evidence compatible with proceeding. Separate these metrology limits from the 5 µm simulation criterion and the illustrative 0.30 mm crossing.
- Keep the proposed ten corners from at least four inserts as a **feasibility pilot**. Time acquisition and reading. The proposed main group needs at least 891 field captures before controls and failures. Confirm that a single insert can realistically supply the assumed three eligible used corners.
- The 3.74 µm half-width is arithmetically correct for the example. The pilot cannot precisely estimate insert clustering from four inserts. Specify the variance estimator, handling of uneven numbers of corners per insert and job differences, and how the proposed upper 80% SD limit will account for clustering. Use a range of plausible correlations and losses. A 150-corner cap is a resource rule. It cannot guarantee precision.
- Specify whether an average corner or average insert gets equal weight, how insert and job effects enter the analysis, the primary 95% interval method, and what happens when the model fails to fit. Show every insert's contrast. Avoid an independent speed effect if speed and job change together.

### 5. Show why label definition can matter to ML · pp. 17–19

The most consequential omission is the **sign of the reader error**. In R15 the combined case gives the test reader −8 µm and low-speed observations −8 µm. Table VIII shows a separate +8 µm reader case. The combined row cannot be reconstructed by adding the displayed rows.

| Existing simulated setting | Additional rank reversals vs matched control | Interpretation |
|---|---:|---|
| Combined, primary proxy noise 0.03 mm | +7.55 percentage points | 14.67% versus 7.12%. The 95% Monte Carlo interval for the difference is +6.75 to +8.35 points. |
| Opposite reader sign, same primary noise | −0.72 points | Secondary sensitivity. Reader allocation matters. |
| Combined, proxy noise 0.01 mm | +12.12 points | Secondary sensitivity. Its interval clears 10 points. It cannot replace the registered primary analysis. |

The primary interval excludes zero, remains below the harm threshold and fails the small-effect rule. That explains **inconclusive**. The signed reversal count also gives a very small loss the same vote as a costly one. Show the cost in µm of selecting the worse model on clean simulated labels, alongside reversal rates. This last analysis would need a separate plan. The absolute clean-label gap was under 5 µm in 40.59% of campaign–fold pairs.

A pooled mean D cannot establish a speed-specific training-to-test offset. Retired endpoint images provide no histories. Keep prediction conditional on a measured difference between groups, defensible label mapping and separate longitudinal records. Compare models on identical visits with whole inserts held out. If those inputs remain unavailable, a rigorous metrology BTP still stands on its own.

## Writing and presentation changes

| Location | Proposed revision |
|---|---|
| Title and abstract, p. 1 | Lead with a precise question. Suggested title **How adhered metal affects optical flank-wear readings in CNC turning**. Drop the coupon resonance sentence from the abstract. State that treated inserts have yet to be measured. |
| Review, pp. 2–12 | Put the closest turning studies in one matrix with outcome, same corner, same stations, treatment sequence, independent reference and missingness. Use “not reported” where appropriate. Keep milling explicitly separate. Condense vibration, thermal and model-family surveys to the design decisions they support. |
| Methods, pp. 13–17 | Replace “freeze” with “specify before measurement” where possible. Define the target population, control outcomes and pause criteria in one table. Add a second reader or blind duplicate readings sufficient to estimate reader effects. |
| Results, pp. 18–22 | Rename the subsection on model selection to make its synthetic origin explicit. Show inputs and denominators alongside headline errors. Keep R15 and registration failures central. Move the coupon, cooling, damping and paired-training details to the computational appendix. |
| p. 20, R01 | State “From layer 1 to layer 4 at 0.5 mm radial depth, the calculated first mode rose by 183–239 Hz for the two primary supports and by 89–239 Hz across all five supports.” The lands are 30 mm in **diameter**. |
| Conclusions, pp. 21–23 | Conclude first with what remains unknown physically. Label simulation decision thresholds as illustrative. Say what will be reported if registration, treatment or recruitment fails. |

### Suggested replacement for the abstract's results and closing sentences

> In 5,000 simulated campaigns, aligned reader and deposit offsets raised the model-ranking reversal rate from 7.12% to 14.67% relative to a randomized error control. The increase fell between the prespecified small-effect and harm criteria. Changing the reader offset's sign removed that increase. We therefore propose to measure both the signed shift and its variation across readers and jobs. Its magnitude on physical inserts remains unknown.

Use the last sentence about variation as an aim only if the recruitment plan supports it. Otherwise limit the aim to signed shifts within the participating jobs. In the oral defence, start with the same corner in three states, then explain why the reader sign matters. Lead with the measurement question before discussing prediction architectures.

## Questions to rehearse

1. **Where was the original edge?** Show the datum and the no-treatment registration error, then explain the separate p and q contributions.
2. **Could the first treatment itself cause the shift?** Yes. Show the controls and the evidence required before attributing D to deposited metal.
3. **How many independent tools do you have?** Report actual jobs, inserts, corners and usable maps separately. A photograph is a repeat measurement.
4. **What would make you stop?** A missing datum, drift beyond the allowance or unexplained shifts on clear controls would stop physical attribution. Low recruitment would limit the precision claim.
5. **Which result is yours?** The public-data reanalyses and simulations are project computations. A prospective test of the signed optical change is the proposed original physical work.

**Decision requested from the team.** Choose the primary population, practical allowance and independent control route before rewriting the methods. No changes to the paper, protocol or experimental decisions are made by this review.
