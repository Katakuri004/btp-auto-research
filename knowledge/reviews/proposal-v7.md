# Critical review of proposal Version 7

29 December 2026. Reviewed: [the 71-page PDF](../../output/pdf/CNC-TURNING-PROPOSAL-V7.pdf). All calculations use public data and are exploratory. Rerun them with [proposal_v7_stress.py](proposal_v7_stress.py), about 25 s.

The same assistant drafted Version 7, so a second reviewer read it without access to the project notes. That reviewer was also an AI. Its strongest claims were rechecked here before use. Scores are judgements, and the “after” scores are estimates.

> **Correction, later on 29 December 2026.** Section 5 first said that nothing was found on how much metal at the edge changes a width in turning. That was wrong. [Lazar et al. (2024)](../cards/lazar2024registration.md), already in the library, give the error in maximum width for four turning images. The row and the novelty options below are corrected. The novelty score was given before this was known and should be read as an upper guide. [Version 8](../../docs/bachelors-proposal-v8/README.md) carries the correction.

## 1. Verdict

| Target | Decision | Why |
|---|---|---|
| Bachelor's project proposal | Accept after major revision, 4.4/10 | Honest and careful. The two halves measure different things |
| Conference paper | Reject as it stands | One lead, three edges, no reader measurements |
| Journal paper | Reject | No independent reference, no treated insert, too few tools |

A paper is judged on its weakest essential part, not on its average. Here those parts are independent samples (2), generality (2) and whether the test can fail (2).

Five hours of desk work would bring the project score to about 6.3 and the paper score to about 6.1. The higher “after” scores also need height maps, more edges or a laboratory trial. Even then a journal would want an independent reference and more tools.

The idea is worth keeping. The present proof of it is weak, and the laboratory plan would miss it.

| Group | Weight, project | Weight, paper | Now | After |
|---|---|---|---|---|
| A. Idea and novelty | 20% | 35% | 4.4 | 6.1 |
| B. Literature review | 15% | 10% | 5.0 | 7.2 |
| C. Photograph study | 15% | 20% | 3.0 | 6.7 |
| D. Laboratory pilot | 15% | 5% | 3.9 | 6.7 |
| E. Network test | 10% | 10% | 6.0 | 7.0 |
| F. Results and evidence | 10% | 15% | 3.0 | 6.4 |
| G. Write-up and conduct | 15% | 5% | 5.6 | 7.6 |
| **Weighted, project** | 100% | | **4.4** | **6.8** |
| **Weighted, paper** | | 100% | **4.2** | **6.6** |

## 2. What the stress tests found

1. **The laboratory pilot would miss the main finding.** In the photographs the visible edge moved 14.4 µm and the wear border 2.9 µm. The pilot measures both states from the original unworn edge (Section 6.9). On these images that would remove the 14.4 µm part and leave about 3 µm, below the pilot's own 5 µm position limit.
2. **The effect is real in these images, but partly built in.** Three checks missing from Version 7:

   | Check | Change in width, metal stretch minus clear stretch |
   |---|---|
   | Metal goes away (23 pairs) | −19.6 µm, negative in 23 of 23 |
   | Metal stays (8 pairs) | −1.3 µm, negative in 5 of 8 |
   | Metal appears (26 pairs) | +16.9 µm, negative in 2 of 26 |
   | Random clear stretches, same three inserts | Spread 10.7 µm. 6% reach −17.3 µm by chance |

   The sign reverses as it should. However, marked metal past the edge counts as edge, so its disappearance must move the edge. The pair count differs from the 22 in Version 7 because the rule for usable positions differs slightly.
3. **The effect on a whole reading depends on which width is reported.** Over 34 photographs with metal (mean land width 70 µm):

   | Reading | Average excess | Largest | Over 15 µm |
   |---|---|---|---|
   | Mean width | 2.8 µm | 12.1 µm | 0 of 34 |
   | Maximum width | 8.5 µm | 34.0 µm | 10 of 34 |

   The widest point lies on marked metal in 21 of 34. Version 7 studies the mean, where the effect is small. The maximum is where it matters. The excess is measured from a line fitted through the clear edge, not from an independent reference.
4. **The “remedy” is nearly certain to succeed.** With a fitted edge the change falls from −19.6 to −4.5 µm on the supplied outlines. The fit replaces the part that moves. The proposed readings would mostly repeat a known answer.
5. **Practice contaminates the test.** The practice pair is CT012_4 at 540 and 570 s. Test pair 8 uses 510 and 540 s. The 540 s photograph is printed in the report with its outline.
6. **The laboratory statistic can mistake noise for an effect.** With no true change, but deposit readings twice as noisy as clear ones, the chosen statistic reports an effect 28% of the time. The signed change does so 2% of the time. For a true 10 µm shift with eight inserts per group, detection is 56% against 87%.
7. **The pilot will probably miss its own targets.** Under its own uncertainty figures:
   - Nine readings fall within 15 µm in both states for about 38% of inserts. The target is 80%.
   - A harmless treatment passes the clear-control check 40% of the time with eight inserts and 56% with ten.
   - Even at 80% usable inserts, both groups succeed at most 46% of the time.
8. **The photographs are not described.** All three edges cut C45 steel with CNMG160608-MM5 inserts, at 130, 180 and 230 m/min. Depth was 1.2, 1.6 and 1.6 mm and feed 0.15, 0.15 and 0.25 mm/rev. Edge and cutting condition cannot be separated. The pilot uses super-duplex steel, so the two halves also differ in material.
9. **The dataset's published wear values never fall.** `VB_Max` does not decrease in any of 569 steps on 58 edges. The maximum taken from the supplied masks falls in 29 of 80 steps, by more than 10 µm in 15. The published values therefore look processed or accumulated. The files read so far do not explain how. Do not treat them as raw readings.
10. **One hoped-for result did not hold.** Metal does not raise the mask maximum above the published value consistently. Relative to photographs without metal, the excess is 42 µm on CT011_1, 11 µm on CT012_4 and −10 µm on CT013_2.

## 3. Smaller errors to correct

- Eq. 1 is after minus before. Eq. 7 is before minus after.
- The caption of Fig. 16 says positive means movement into the flank. That is wrong for the width panel.
- The abstract averages pairs. Averaging the three edges equally gives −20.4 µm in place of −17.3 µm.
- The 15 µm limit comes from a 300 µm land. These lands average 70 µm, so give percentages too.
- The limit of six confirmed pairs out of twelve has no reason given.
- Check the supervisor's name. “M.S. Niranjan Ashish Kumar Mishra” may be two names run together.

## 4. Scores, 44 metrics

5 is ordinary for a final-year project, 7 is good, 9 would stand in a strong journal. “After” assumes the listed fix is done and works. Some fixes need more than five hours.

### A. Idea and novelty: 4.4 now, 6.1 after

| Metric | Now | After | Gain | Main problem | Fix |
|---|---|---|---|---|---|
| Importance of the problem | 6 | 7 | +1 | Real, but the harm is shown only by an invented 0.31 / 0.29 mm example (p. 1) | Use the measured effect on maximum width (finding 3) as the motivation |
| Clarity of the question | 5 | 8 | +3 | Two questions that measure the width from two different edges | One question: how much does metal at the edge change mean and maximum width? |
| Novelty of the photograph study | 4 | 6 | +2 | Effect on width is new in what we read. The proof is close to true by definition | Report mean and maximum width with a clear control, and check them against the height maps |
| Novelty of the laboratory pilot | 4 | 5 | +1 | Measuring again after cleaning is known (refs 5, 17, 18). Only the clear control is new | Lead with the control inside the same insert |
| Novelty of the network | 3 | 4 | +1 | Standard network, simulated patches, no gain | Present it as a reported negative, not a contribution |
| Strength of the gap argument | 5 | 7 | +2 | Rests on “in the sources reviewed here”, with no search record | Add a search table with terms, dates and counts |
| Size of the contribution | 4 | 6 | +2 | One lead from three edges | One solid result with a correction others can use |

### B. Literature review: 5.0 now, 7.2 after

| Metric | Now | After | Gain | Main problem | Fix |
|---|---|---|---|---|---|
| Relevance of sources | 7 | 8 | +1 | Most entries support a design choice | Cut the weakest three or four |
| Coverage | 4 | 7 | +3 | No review of vision-based wear measurement, no network with a built-up edge class, no built-up edge mechanics, and the dataset author's own height-map paper is missing | Add the six items in section 5 |
| Recency | 7 | 7 | +0 | Many sources from 2023 to 2026 | None needed |
| Synthesis | 4 | 7 | +3 | One paper after another, with little comparison | Add one matrix: who measured, before or after cleaning, which edge, which width, control or not |
| Search transparency | 3 | 7 | +4 | No databases, terms or exclusion counts | Half a page from the existing source table |

### C. Photograph study: 3.0 now, 6.7 after

| Metric | Now | After | Gain | Main problem | Fix |
|---|---|---|---|---|---|
| Design | 4 | 7 | +3 | Good internal control, but pairs are not needed to see metal past the edge | Use all 34 single photographs, keep pairs as a check |
| Null tests | 4 | 8 | +4 | V7 shows none | Add the three tests in finding 2. They are already run |
| Independent samples | 2 | 4 | +2 | Three edges, 18 of 22 pairs from one | Trace metal on more edges. The dataset has 37 stainless edges |
| Blinding and contamination | 3 | 7 | +4 | The practice photograph is also a test photograph. Readers know the expected answer | New practice pair, readers from outside the group |
| Can it fail? | 2 | 7 | +5 | The fitted-edge “remedy” succeeds almost by construction, and “disappears” has no number | Set limits first and test the fitted edge against the height maps |
| Quality of the reference | 3 | 7 | +4 | Outlines of unknown method. The upper edge was never checked for repeatability | Height maps, plus a 150× / 100× check of the upper edge |

### D. Laboratory pilot: 3.9 now, 6.7 after

| Metric | Now | After | Gain | Main problem | Fix |
|---|---|---|---|---|---|
| Link to the main finding | 3 | 8 | +5 | The pilot measures from the original edge, so it removes the very effect the photographs found | Record every width from both edges and make the difference a main result |
| Main statistic | 4 | 8 | +4 | The average size of change rises with noise alone | Use the signed change |
| Power and targets | 3 | 6 | +3 | No detectable effect is stated, and targets conflict with the proposal's own uncertainty | Set limits after a five-insert trial |
| Confounding | 4 | 7 | +3 | Deposit and clear inserts may differ in wear and cutting time | Compare covered and clear stretches of the same insert |
| Original-edge matching | 4 | 6 | +2 | The plan needs the unworn view, but V7's own test matched it in only 7 of 49 cases | Add fixed marks outside the wear area and test them first |
| Treatment and safety | 6 | 7 | +1 | Approval is required, but the method is undecided and has one week | Try soft removal first, allow three weeks |
| Schedule, stock and cost | 3 | 5 | +2 | No cost. 3,960 station readings. Steel use assumes one minute per insert | Get quotes and the time to a readable land |

### E. Network test: 6.0 now, 7.0 after

| Metric | Now | After | Gain | Main problem | Fix |
|---|---|---|---|---|---|
| Test rigour | 8 | 8 | +0 | Whole inserts held out, plan fixed first, two inserts withheld | Keep |
| Choice of baseline | 7 | 7 | +0 | A strong, simple baseline that won | Keep |
| Usefulness | 4 | 5 | +1 | Simulated patches cover the border. Real metal seldom does (4%) | Say so beside the result |
| Reporting | 5 | 8 | +3 | Omits the 15.1 µm error on the visible border and that two steels are mixed. Says “inconclusive” although the interval excludes the 2 µm target | Three sentences |

### F. Results and evidence: 3.0 now, 6.4 after

| Metric | Now | After | Gain | Main problem | Fix |
|---|---|---|---|---|---|
| Validity of the main result | 4 | 6 | +2 | Survives the null tests, but is partly built in | Show the tests and state the circular part |
| Practical size | 3 | 7 | +4 | V7 never says how a whole reading changes | Add finding 3 |
| Robustness | 4 | 7 | +3 | Clear stretches appear to shrink in 10 of 22 pairs, one by 28.9 µm | Tabulate the clear changes and repeat without that pair |
| Generality | 2 | 4 | +2 | One steel (C45), three edges, each at a different speed | Add stainless edges. State the limit |
| Description of the data | 2 | 8 | +6 | Material, insert, speed, feed and depth of the photographs are missing | One table from the dataset workbook |

### G. Write-up and conduct: 5.6 now, 7.6 after

| Metric | Now | After | Gain | Main problem | Fix |
|---|---|---|---|---|---|
| Title | 4 | 7 | +3 | Promises deposit removal. Nothing has been removed | Rename, if the supervisor agrees |
| Abstract | 5 | 7 | +2 | Gives 17 µm without the selection caution or the land width | Add both in one sentence |
| Structure and length | 4 | 7 | +3 | 71 pages, 32 tables. Sections 7.2 to 7.6 barely serve the question | Move them to an appendix, aim for about 45 pages |
| Discussion | 5 | 7 | +2 | Misses the conflict between the two edges | One page on what each reference measures |
| Honesty about limits | 8 | 9 | +1 | The best feature | Carry the cautions into the abstract |
| Writing | 7 | 8 | +1 | Clear, but clipped and list-like | Read aloud and join short sentences |
| Figures and tables | 6 | 8 | +2 | Fig. 16 caption is wrong for width. Eq. 1 and Eq. 7 use opposite signs | Fix both, cut about ten tables |
| Reproducibility | 7 | 8 | +1 | Scripts and values supplied. Some inputs are local only | Add download steps for the exact files |
| Integrity and authorship | 6 | 8 | +2 | AI use is declared. The draft is unsigned, and members must be able to defend it | Each member owns and presents one chapter |
| Efficiency of the work | 4 | 7 | +3 | Much effort on matching, simulation and a network that did not change the answer | Follow the five-hour plan in section 6 |

## 5. Novelty

| Claim | What already exists | Threat |
|---|---|---|
| Metal as a separate class in wear images | Lutz et al. 2019 label built-up edge, flank wear and groove separately and report width errors of 17.1 µm (automatic) and 30.6 µm (manual). [Slides read](https://stevenputtemans.github.io/AMV2019/presentations/benjamin_lutz.pdf) | High |
| Metal mistaken for wear | Sousa et al. 2025 note this for end mills in electron microscope images. Milling, not turning. [Text read in part](https://doi.org/10.32604/cmc.2025.062133) | Medium |
| Metal hides the wear surface | Hoier et al. 2018 compare the land before and after acid removal. One width (185 µm) is given. [Text read in part](https://research.chalmers.se/publication/506873/file/506873_Fulltext.pdf) | Medium |
| Height maps for flank wear on this kind of image | Schibsdat and Dege 2025, by the dataset's author. [Abstract record](https://tore.tuhh.de/entities/publication/b79abaa4-796a-47c6-803b-26b31aaaccb1). Not cited in Version 7 | High for any network, low for bias |
| Volume of adhered metal from 3D scans | A [2026 paper on cermet inserts](https://link.springer.com/article/10.1007/s00170-026-19707-w), seen only in a search summary | Unknown, read before claiming |
| How much metal at the edge changes mean and maximum flank wear width in turning | Lazar et al. 2024 give the maximum width on four images of turning AISI 316: 15 to 988% too high with no edge line, 10 to 23% with a straight line, 1 to 3.5% with the unworn edge (C270). [Text read in full](https://doi.org/10.3390/s24237458) | High for the maximum. The mean width, repeated visits and a clear control on the same edge were not found |

**Best route to better novelty**

| Option | Novelty of the photograph study | Needs | Risk |
|---|---|---|---|
| Present state | 4 | | |
| 1. Report the effect on maximum width as well as mean width, with the null tests | 5 | Desk work, results already here | Still three edges, one steel |
| 2. Option 1, checked against height maps | 6 to 7 | Height maps for the three edges, roughly 11 MB per view. They exist for CT012_4. The other two were not confirmed | Matching to the unworn edge may fail |
| 3. Option 2, with stainless steel edges added | 7 | Metal traced by hand on more edges | Reader time beyond five hours |
| 4. Laboratory pilot with both edge references | 7 to 8 | Machine, microscope, approval | No access at present |

Literature to add: Lutz et al. 2019, Schibsdat and Dege 2025, Sousa et al. 2025, a [2023 review of image processing for tool monitoring](https://link.springer.com/article/10.1007/s00170-023-12679-1) (not read), a source on built-up edge mechanics, and a reader repeatability study. Read each one first.

## 6. What to do with five hours

| Order | Work | Time | Main gain |
|---|---|---|---|
| 1 | Correct section 3, the practice pair, the data table and the network reporting | 45 min | Description of data +6, reporting +3 |
| 2 | Add the null tests and the mean and maximum table | 45 min | Null tests +4, practical size +4 |
| 3 | Redesign the pilot: two edges, signed change, same-insert control | 45 min | Link to finding +5, main statistic +4 |
| 4 | Literature matrix, search record and missing sources | 60 min | Coverage +3, synthesis +3 |
| 5 | Two outside readers, 24 photographs each | About 90 min each, in parallel | Blinding +4 |
| 6 | Cut to about 45 pages and rename | 15 min | Length +3, title +3 |

Times are for the team with AI help and are estimates. Height maps come next, as separate work.

## 7. What is already good

- Whole inserts were held out, the plan was fixed before the network run, and the failure is reported.
- The body admits that 22 pairs are not 22 tools.
- Quoted values match the saved files. The second reviewer also confirmed the uncertainty sum, the rotation example and the metal removal figures.
- Limits are stated more openly than is usual in student work.

## 8. Not checked

The review did not recheck every cited paper against its source, the ISO clauses, or the network code. The novelty search was short and is not systematic.
