Skills invoked: `paper-lookup` (Crossref, Semantic Scholar and OpenAlex lookups for the one non-patent record), `citation-management` (Crossref DOI check), `scientific-critical-thinking` (element-by-element appraisal and verdict). Rules followed: AGENTS.md (no invented identifiers; access level recorded per document; turning and milling kept apart).

# Adversarial prior-art attack on S-C (patents and industrial documents)

**25 December 2026 · adversarial, exploratory, not systematic.** The aim was to find prior art that anticipates S-C, not to defend it.

**Candidate S-C.** Every tool-inspection visit in CNC turning adds two matched short cuts on the same worn insert. Cut A runs at the production cutting speed. Cut B runs at a common, fixed reference speed. The B observation (vibration, force or current features) is used to estimate continuous flank wear VB (mm) at production speeds not seen in training, and is compared against using the A cut alone.

**Elements tested.**
- **E1:** same insert at the visit.
- **E2:** two speeds per visit.
- **E3:** a fixed reference condition (speed) common to all histories.
- **E4:** continuous VB output in mm.
- **E5:** generalisation to a held-out production speed.
- **E6:** cost or cycle-time accounting.

> UNCERTAIN: access limits. Google Patents returned its "automated queries" block page (HTTP 503) to both WebFetch and curl. That page is bot detection, and no attempt was made to get around it. Justia, FreePatentsOnline and the old Espacenet interface returned 403. The USPTO ppubs session endpoint returned 404. All patent full texts below come from **DEPATISnet (DPMA)**. That covers USPTO XML for US documents, DPMA XML for DE, the WO text, and WIPO Translate machine translation for JP and CN. DEPATISnet text searching covers title, abstract and claims (TI/AB/CL/BI), not descriptions. JP documents can be searched only through their English abstracts, and JP records often carry no CPC. No native-language J-PlatPat or CNIPA search was run. **A zero result below does not show that nothing exists.**

Reproducible endpoints (DEPATISnet, accessed 25 Dec 2026, User-Agent `btp-lit-agent/1.0`):
- Bibliographic record: `depatisnet?action=bibdat&docid=<ID>`
- Full text: `depatisnet/<ID>_text.pdf?action=textpdf&docid=<ID>` (an HTML text rendering)
- Family: `depatisnet?...content=familie&action=treffer&docid=<ID>`
- Forward citations: `action=bibdat&docid=<ID>&zd=1`
- Expert search: a POST of `query=` to `depatisnet?...content=experte&action=treffer`

## 1. Query log

Counts are the totals DEPATISnet reported, or the number of links WebSearch displayed. "Screened" means every listed title was read; abstracts were then read for plausible hits.

| # | Source | Exact query / action | Hits | Screened |
|---|---|---|---:|---:|
| G1–G2 | Google Patents (WebFetch, curl) | US10705000B2, DE102020203375A1 pages | HTTP 503 block page | 0 |
| G3–G6 | Justia, FPO, Espacenet, ppubs | US10705000B2 | 403 / 403 / 403 / 404 | 0 |
| F1 | DEPATISnet family | US000010705000B2 | 8 | 8 |
| F2 | DEPATISnet family | JP000005543890B2 | 2 | 2 |
| F3 | DEPATISnet family | DE102020203375A1 | 4 | 4 |
| F4 | DEPATISnet family | WO002011148157A2 (lead check) | 3 | 3 |
| C1–C6 | DEPATISnet forward citations | JP5543890B2; JP2012076168A; US10705000B2; DE102018128186A1; DE102020203375A1; WO2021185820A1 | 0; 13; 0; 3; 1; 3 | all (abstracts read) |
| D0 | DEPATISnet expert | `CPC=B23Q17/0957` | 2,393 | 25 (syntax test only) |
| D1 | DEPATISnet expert | `AB=(wear UND ("test machining" ODER "test cutting" ODER "test cut" ODER "trial cutting" ODER "trial machining" ODER "diagnostic machining" ODER "test workpiece" ODER "test piece machining"))` | 36 | 36 |
| D2 | DEPATISnet expert | `AB=(wear UND ("reference machining condition" ODER "reference cutting condition" ODER "predetermined machining condition" ODER "predetermined cutting condition" ODER "standard cutting condition" ODER "standard machining condition" ODER "same machining condition" ODER "identical machining condition" ODER "same cutting condition" ODER "constant cutting condition" ODER "reference processing condition" ODER "predetermined processing condition"))` | 4 | 4 |
| D3 | DEPATISnet expert | `AB=(wear UND tool UND ("second rotation speed" ODER "second spindle speed" ODER "different rotation speed" ODER "different rotational speed" ODER "second rotational speed" ODER "different spindle speed(s)" ODER "two rotation speeds" ODER "second cutting speed" ODER "different cutting speeds" ODER "two cutting speeds" ODER "plurality of cutting/rotation speeds" ODER "changing the spindle/rotation speed" ODER "spindle/rotation speed is changed"))` | 7 | 7 |
| D4 | DEPATISnet expert | `CL=(Verschleiß ODER Verschleißzustand ODER Werkzeugverschleiß ODER Verschleisszustand ODER Werkzeugverschleiss) UND CL=(Testbearbeitung ODER Referenzschnitt ODER Testschnitt ODER Prüfschnitt ODER Messschnitt ODER Probeschnitt ODER Referenzbearbeitung ODER Probebearbeitung ODER Testwerkstück ODER Referenzwerkstück ODER Prüfwerkstück)` | 8 | 8 |
| D4b | DEPATISnet expert | the same German terms, restricted to `AB=` | 0 | 0 |
| D5 | DEPATISnet expert | `CL=("tool wear" ODER abrasion) UND CL=("test machining" ODER "test cutting" ODER "trial machining")` | 36 | 36 |
| D6 | DEPATISnet expert | `CL=(tool UND wear UND "test machining")` | 4 | 4 |
| D7 | DEPATISnet expert | `AB=(wear UND ("test processing" ODER "trial processing" ODER "test work" ODER "dummy workpiece" ODER "dummy work" ODER "sacrificial workpiece" ODER "reference workpiece" ODER "calibration cut" ODER "reference cut" ODER "reference cutting" ODER "measurement cut" ODER "inspection machining" ODER "diagnosis machining" ODER "diagnostic cutting" ODER "diagnosis cutting"))` | 30 | 30 |
| D8 | DEPATISnet expert | `CPC=(B23Q17/0957 ODER B23Q17/0995 ODER B23Q17/098 ODER G05B19/4065) UND AB=(wear UND ("spindle speed" ODER "rotation speed" ODER "rotational speed" ODER "cutting speed" ODER "rotating speed") UND (different ODER second ODER changed ODER changing ODER predetermined ODER reference ODER test ODER trial))` | 9 | 9 |
| D9 | DEPATISnet expert | `CPC=(G05B19/4065 ODER B23Q17/0957 ODER B23Q17/0995 ODER B23Q17/098 ODER G01N3/58) UND AB=("test machining" ODER "test cut" ODER "test cutting" ODER "reference cut" ODER "trial machining" ODER "trial cutting" ODER "test processing" ODER "sacrificial" ODER "test workpiece" ODER Opferwerkstück ODER Testbearbeitung)` | 28 | 28 |
| D10 | DEPATISnet expert | `AB=(wear UND (tool ODER cutter) UND ("standard working condition(s)" ODER "reference working condition(s)" ODER "benchmark working condition" ODER "reference condition" ODER "benchmark condition" ODER "calibration condition" ODER "standard condition" ODER "reference state"))` | 3 | 3 |
| D11 | DEPATISnet expert | `PA=(OKUMA ODER FANUC ODER MAZAK ODER JTEKT ODER DMG ODER MITSUBISHI ODER NAKAMURA ODER MAKINO ODER BROTHER ODER HITACHI ODER TOYODA ODER MORI) UND AB=((wear ODER abrasion) UND (speed terms as D8 + "number of rotations" ODER "revolution speed") UND (different ODER second ODER changed ODER changing ODER change ODER plurality))` | 62 | 62 |
| D12 | DEPATISnet expert | `AB=(wear UND (cutter ODER tool) UND ("variable speed" ODER "variable rotating speed" ODER "variable cutting speed" ODER "speed change" ODER "speed changing" ODER "step change") UND (trial ODER test ODER detect ODER identify ODER estimate))` | 2 | 2 |
| D13 | DEPATISnet expert | `AB=(("flank wear" ODER "rear cutter surface" ODER "rear tool face" ODER "flank face wear") UND (trial ODER test ODER reference ODER standard) UND ("cutting speed" ODER "rotating speed" ODER "spindle speed"))` | 8 | 8 |
| D14–17 | DEPATISnet expert | `BI=("reference cutting condition")`; `BI=("reference cut" UND "tool wear")`; `BI=("test cut" UND "tool wear" UND "cutting speed" UND lathe)`; `BI=(Referenzschnitt UND Werkzeugverschleiß)` | 18; 2; 1; 0 | all |
| W1 | WebSearch (extended) | `patent tool wear estimation lathe "reference cutting condition" test cut same tool different spindle speed vibration flank wear amount` | 10 | 10 |
| W2 | WebSearch (extended) | `工具摩耗 検出 特許 主軸回転数 変更 基準加工 試し加工 摩耗量 推定 旋盤` | 9 | 9 |
| W3 | WebSearch (extended) | `patent "wear" "reference machining" OR "reference cut" "predetermined cutting condition" machine learning wear amount estimation machine tool "regardless of machining conditions"` | 9 | 9 |
| W4 | WebSearch | `Artis Marposs Montronix tool monitoring "reference cut" OR "teach-in" OR "learning cut" turning wear limit cutting conditions change` | 18 | 18 |
| W5 | WebSearch | `machine tool controller wear check "test cut" OR "measuring cut" OR "reference machining" every tool change spindle load same program DMG MORI OR Mazak OR Okuma OR Siemens OR Heidenhain tool wear diagnosis` | 10 | 10 |
| W6 | WebSearch (extended) | `patent tool wear "reference rotational speed" OR "reference spindle speed" OR "reference cutting speed" measure vibration at reference speed compare wear determination machine tool` | 10 | 10 |
| W7 | WebSearch (extended) | `patent CN 刀具磨损 检测 方法 "试切" 固定 切削参数 不同 转速 后刀面磨损量 预测 车削` | 9 | 9 |
| W8 | WebSearch | `Heidenhain AFC adaptive feed control teach-in cut reference spindle power tool wear monitoring "teach-in cut"` | 10 | 10 |
| W9 | WebSearch | `"Referenzschnitt" OR "Messschnitt" Werkzeugverschleiß Patent Drehmaschine Schnittgeschwindigkeit Referenzbedingung Verschleißmarkenbreite Schätzung` | 10 | 10 |
| W10 | WebSearch (extended) | `patent Siemens OR Bosch OR Trumpf "reference process" OR "reference machining operation" tool wear model transfer different cutting parameters measured periodically same tool wear state estimate` | 9 | 9 |
| P1 | Crossref / S2 / OpenAlex (`paper-lookup`) | Szecsi 1998 title, then DOI | 1 record; abstract withheld by publisher in S2 and OpenAlex; ScienceDirect 403 | 1 |

## 2. Documents read: what each discloses

Access levels: **FULL** means claims and description were read (MT = machine translation). **PART** means the description was searched by keyword and passages were read, but not the whole document. **ABS** means abstract only. **SNIP** means a search-engine summary only. Paragraph numbers follow the DEPATISnet text.

**Okuma, JP5543890B2.** Tool wear detection method and machine tool. Application JP2010-222087, filed 30.09.2010. A-publication JP2012076168A (19.04.2012), granted 09.07.2014. The DEPATISnet record of the B-document has no applicant field; the A-publication lists OKUMA MACHINERY WORKS LTD. The family search returned only these two JP members. **Access: FULL (MT, WIPO Translate).**
- Claims 1, 2, 5 and 6 work as follows. An air-cut spectrum at speed 1 sets a threshold. The tool then cuts at speed 1 and at "a second rotation speed different from the first". The dominant above-threshold frequency is found at each speed. The tool is declared worn when the two frequencies coincide within a preset range. Claim 2 subtracts the air-cut spectrum.
- [0012]–[0014]: the second speed is "preset". [0018] gives the example 2250 vs 2350 min⁻¹, with 5670 Hz at both.
- [0027]: NC lathes are named as applicable. The embodiment is a vertical machining centre.
- **[0004] attacks reference values from "test processing under various processing conditions".** They cost labour and time and "cannot be applied in processing other than the determined processing condition". [0008] and [0019] claim versatility across machining conditions without such references.
- The output is binary. There is no VB, no regression and no held-out test.

**Fanuc, US10705000B2.** Tool-life determination device. Priority JP2017-223959 (21.11.2017). Family: US20190154557A1, JP2019093469A, JP6649348B2, DE102018128186A1/B4, CN109807685A/B. Inventors Furuya and Nagasue. **Access: FULL (USPTO XML).**
- Machine: a rotating tool on a processing head, with the test workpiece on the stage ([0020]–[0023]). Lathes are not mentioned (0 hits).
- A new-tool load pattern on a test workpiece fitted with a load sensor is stored. The same test cut is repeated "periodically in a predetermined cycle or ... when the workpiece W is being replaced" ([0029]).
- Claim 1 judges against a reference abrasion value and a reference breakage value (examples +20 % and +70 % of the new-tool maximum, [0028]). [0039] offers several stepwise abrasion levels.
- **Rationale, [0037] and [0050]:** unlike measuring during production, "a fixed processing condition can be maintained", which is said to increase accuracy. [0049] says the test is processed "under the same processing condition as the first time". Claim 4 covers several regions "under identical processing conditions" with a correction table.
- [0046]: torque or vibration may replace the load.
- No production-condition pairing, no speed change, no VB, no numbers.

**Avantec, DE102020203375A1.** Filed 17.03.2020 with no priority claim; published 23.09.2021. Family: WO2021185820A1, EP4121826A1, DE112021001657A5. Inventors Abel, G. Werthwein and U. Werthwein. CPC G05B19/4065. The search report cites the Fanuc DE family member DE102018128186A1. **Access: FULL (DPMA XML).**
- Process: milling ([0002], [0034], [0066]). There are 0 hits for turning terms.
- Claim 1 runs a test cut on a sacrificial workpiece in the new state and again after a defined amount of production. The wear state comes from comparing the two sets of measured values.
- Claims 4–6 run a separate test per wear type with its own sacrificial workpiece and machining parameters. The test cuts are called "Referenzschnitt" ([0050], [0053]).
- [0048] uses defined cutting speed, spindle speed and feed. [0052] repeats the test under "the conditions fixed for the first test measurement in the new state".
- **[0078], flank wear:** a soft sacrificial material, very low feed, "a low cutting speed and possibly also running through a speed scale", with force measurement.
- [0056]–[0058]: the output is a wear state per wear type, a failure probability and a recommendation (reduce speed, raise feed, change the tool).
- No VB in mm and no ML (0 hits). Cost appears only as motivation: tools are changed too early ([0013]–[0014]).

**Avantec (Werthwein), WO2023036828A1.** Priority DE102021210051 (10.09.2021). EP4399502A1 is in the family. DE102022209160A1 (same applicant and title) is probably related, but the link is unconfirmed. This application is not a family member of DE102020203375A1. **Access: FULL (WO text).**
- Claim 1 adds a predefined feed direction and feed speed, and force sensing at a defined angle. Claim 2 is milling.
- A "tool/sacrificial-material reference curve" is built by joining force values from repeated test cuts "under optionally the same process conditions". The "degree of wear and the permissible limits ... are defined visually", and the limit force is stored as a switch-off or warning point.
- One cutter revolution is said to be enough, so little sacrificial material is used.
- The text inherits the flank-wear passage with "speed scale".

**Univ. Chongqing Sci. & Tech., CN113601264A.** Filed 01.09.2021, published 05.11.2021. **Access: FULL (MT).**
- Process: **turning.** Embodiment 3 is outer-diameter turning at Vc 60 m/min, f 0.3 mm/rev, ap 0.3 mm, with Fz as the signal.
- At each inspection the same worn tool makes 2 or 3 groups of 6 trial cuts. **Vc is held at the "inspected-state" speed.** Feed f1…f6 is varied, and ap in a second group.
- The method fits the difference in signal against feed. It splits the flank-face signal into "absolute", "inherent" and "additional consumption".
- Outputs: M1 = F(ΔEA), 8.94 N against a new-tool check of 10.71 N, and c % = 13.18 %. These are continuous, but in signal units, not mm.
- [0004]–[0005]: it needs no new tool and no reference curve, and targets single-piece and small-batch production.
- No reference speed and no held-out-speed test.

**Esterling, Fussell, Jerard, Schuyler and Xu, US20080161959A1.** The applicants are the individual inventors; their institutional affiliation is not stated in the text read. Filed 03.12.2007, claiming US provisional 60/872,151 (01.12.2006). Grant status UNKNOWN. **Access: FULL (USPTO XML).**
- Process: milling ([0045]–[0046]).
- Claim 1 covers "performing at least two different cutting operations" and fitting P = Ktc·MRR + Kte·CA. The change in Kte and Ktc over tool use is the wear measure.
- [0010]: the parameters are "independent of the geometrically variable cutting conditions".
- [0009]: recorded tool cuts or learning cuts are impractical for small batches.
- The conditions come from in-situ production geometry. There is no dedicated reference cut and no speed reference.

**Ricoh, US20230008247A1.** EP4116784A1 has the same applicant and title, but its family link was not checked. Priority JP2021-112421 (06.07.2021) and JP2022-086916. **Access: FULL (USPTO XML; claims and key passages read).**
- Claim 1 runs a test cut on a separate test piece "in each cycle of machining", under "a test machining condition **corresponding to** a machining condition of the machining on the workpiece". [0077] prefers the same conditions as production.
- Claim 4 computes the degree of abnormality "using learning means". [0089] uses a Mahalanobis distance, and [0104] lists the wear degree as an index.
- Process: drill, end mill or face mill. There are 0 lathe hits.
- **This test cut mirrors production conditions (like S-C's A on a test piece). It is not a common reference.**

**Honda, JPH04159060A.** Cutting tool inspection method in an NC machining device. Filed 19.10.1990. It is cited against the Fanuc patent. **Access: ABS.** At tool exchange, a test workpiece is cut "on a given machining condition", and cutting capacity and cut-surface precision decide whether the tool is fit. The output is pass or fail.

**Fanuc, JPH0854915A.** Machining load monitor system, 1994. **Access: ABS.** Load from a trial run of the same program is stored, and later production loads are compared with it. This is a first-part reference.

**Okuma, JP2017024112A.** **Access: ABS.** The mean spindle load and the rotation-frequency component are stored "on the same machining condition". Wear is declared when the mean rises while the rotation component stays constant. Passive.

**Battelle (S. B. Rao), US4559600A**, 1985. **Access: PART** (description passages read; claims not read).
- Process: turning experiments (base condition 600 ft/min).
- A wear index from the ratio of dynamic force to vibration at the tool-holder natural frequency is said to be "dependent on the wear land and independent of all other cutting process variables". Fig. 6 shows wear index against wear land at three cutting speeds.
- This is a passive, condition-invariant feature with no extra cut.

**Esterling, US7536237B2.** **Access: ABS.** A sacrificial workpiece and sacrificial part program are chosen "to provide sufficient robustness in cutting conditions to accurately determine the process model parameters". The purpose is calibrating sensors to force, not wear.

**Other screened records (ABS or less).** None of these is closer than closeness 1.
- RU2658091C1: a run-to-failure calibration test cut fixes a ratio of vibro-acoustic amplitudes; production cuts are then compared with it.
- CN122634527A (25.08.2026; PART): a "reference working condition" (example 160 m/min, 0.15 mm/rev, 1.0 mm, 220 HB) normalises a life model. VB recursion is corrected by microscope measurement. Turning, passive, no extra cut.
- CN119188419A: domain generalisation across spindle speeds, milling, passive.
- US12669795B2: force decoupling under variable conditions, passive.
- US4228514A (Bell Labs): drill speed before entry and after exit, so speed is an output.
- US4031368A: adaptive control. A keyword search of its full text found no test cut and no speed perturbation.
- WO2020213387A1 (Omron), JPH0885047A, WO2016189911A1 / JP2016215333A (DMG Mori spectrogram display), CN104741638A, KR102014083198A: all passive or off-topic.

**Industrial literature (SNIP).**
- Heidenhain AFC "teach-in cut" records the maximum spindle power at the *production* condition and sets feed and wear limits from it (milling).
- The Marposs and Artis pages retrieved describe user-set limits. No reference cut is documented in them.

**Non-patent record.** Szecsi, T. (1998), *Automatic cutting-tool condition monitoring on CNC lathes*, J. Mater. Process. Technol. 77(1–3), 64–69, doi:10.1016/s0924-0136(97)00395-6 (Crossref-verified). **Access: SNIP only.** A search summary reports a relation between axial force "at a fixed pressing depth" and flank wear. That may be a diagnostic action on a lathe; the method is UNKNOWN and should not be cited until the abstract has been read.

## 3. Claim-element matrix

Y = disclosed; P = partly or only in spirit; N = not disclosed; ? = unknown at this access level. The Kaye and Moriwaki rows come from `lit-B-active-sensing.md` and were not re-read here.

| Document | Process | Access | E1 same tool at visit | E2 two speeds per visit | E3 fixed common reference | E4 continuous VB (mm) | E5 held-out production speed | E6 cost / cycle time |
|---|---|---|---|---|---|---|---|---|
| Okuma JP5543890B2 (+JP2012076168A) | Machining centre; NC lathe "applicable" | FULL (MT) | Y | **Y** (speed 1 and preset speed 2) | P (speed 2 is preset, but it acts as a perturbation, not a cross-history reference) | N (binary flag) | P (claims versatility across conditions; not tested) | P ("short time"; not quantified) |
| Fanuc US10705000B2 family | Rotating tool (milling type) | FULL | Y | N | **Y** (same test condition each time, [0049]) | N (thresholds; stepwise optional) | N (only a rationale: avoid production variation, [0037]) | P (cheap sensor; no time accounting) |
| Avantec DE102020203375A1 / WO2021185820A1 | Milling | FULL | Y | P (speed sweep on sacrificial piece, not paired with production speed, [0078]) | **Y** (defined Vc, n, f per wear type, [0048], [0052]) | N (wear state per type) | N | N (motivation only) |
| Werthwein WO2023036828A1 | Milling | FULL | Y | P (inherited speed-scale text) | Y (predefined feed, same process conditions) | P (reference curve of force vs visually rated wear degree) | N | P (one revolution; minimal material) |
| CN113601264A | **Turning** | FULL (MT) | Y | N (Vc fixed; f and ap varied) | P (fixed trial plan tied to the inspected state; rejects reference curves) | P (continuous flank index in N and %, not mm) | N | N (12–18 trial cuts; no cost) |
| US20080161959A1 | Milling | FULL | Y | P (≥ 2 conditions; MRR and feed, not speed; in situ) | N | N (Kte index) | P (claims geometry independence; not tested) | N |
| Ricoh US20230008247A1 | Drill / end mill | FULL | Y | N | P (same test machining repeated each cycle, but it mirrors the production condition) | N (abnormality degree, ML) | N | N |
| Honda JPH04159060A | NC machining (spindle tool) | ABS | Y (at tool exchange) | N | Y ("given machining condition") | N | N | N |
| Fanuc JPH0854915A; Heidenhain AFC | NC / milling | ABS; SNIP | Y | N | N (first-part reference at the production condition) | N | N | N |
| Okuma JP2017024112A | NC | ABS | Y | N | P (stored "same machining condition") | N | N | N |
| Battelle US4559600A | Turning (tests) | PART | passive | N | N | P (wear index vs wear land) | P (claimed independence; 3 speeds) | N |
| CN122634527A | Turning | PART | passive | N | P (reference condition normalises a life model) | Y (VB recursion with microscope correction) | ? | N |
| CN119188419A | Milling | ABS | passive | N | N | ? | P (cross-speed domain generalisation) | N |
| Moriwaki 2004 (lit-B) | Turning | per lit-B | Y | N (feed varied in an extra cycle) | P | Y (calculated VB) | N | ? |
| Kaye 1993/1995 (lit-B) | Turning | per lit-B | passive | N (speed is an output) | N | ? | N | N |

**No row is Y on E2 + E3 + E4 + E5.** Every element of S-C except E5 is covered Y or P by at least one document. E5 is only claimed in spirit, by Battelle, Okuma and US20080161959A1, and none of them tests it.

## 4. Verdict (scientific-critical-thinking)

**Single-document, patentability-style anticipation: not found.** No document read discloses, in one embodiment, all of the following:
- the same turning insert;
- a production-speed cut and a fixed reference-speed cut at each visit;
- a learned estimate of VB in mm;
- evaluation at an unseen production speed.

The closest single documents are Okuma (E1, E2 and a preset second speed) and Fanuc, Avantec and Werthwein (E1 and E3). This conclusion carries the access limits stated at the top. JP and CN texts were machine-translated, description text could not be searched, and Google Patents could not be used.

**Obviousness: high risk. The method itself should be treated as not novel.**
- **Fixed-condition diagnostic cuts with the same tool.** These are claimed repeatedly: Honda 1990, Fanuc 2017, Avantec 2020, Werthwein 2021. Each comes with the explicit rationale that a fixed condition removes production variability (Fanuc [0037], [0050]).
- **A low-speed reference with a speed sweep for flank wear.** Avantec [0078] already suggests exactly this, so choosing a low B speed is not new either.
- **A second commanded speed on the same tool at one visit.** Okuma claims this.
- **A turning-specific trial cut on the worn insert at each inspection with a continuous flank-wear indicator.** CN113601264A discloses this, and so does Moriwaki (calculated VB).
- **A learned model on test-cut features.** Ricoh claim 4 covers this.

Taken together, the step to "an A cut plus a reference B cut, fed to an ML regressor of VB" would be judged routine by a reviewer, or by an examiner who held these documents. This is an inference, not a legal opinion.

**What S-C cannot claim:**
- a "new diagnostic method";
- "first use of a reference cut or a reference speed for wear";
- "first to use two speeds on one tool";
- "first continuous wear estimate from a test cut".

**What S-C can still defend:**
1. **An empirical, controlled benchmark of incremental predictive value, in turning.** The question is how much a common reference-speed observation adds to continuous VB (mm) estimation at held-out production speeds. It would be measured against matched-budget controls (A-only, AA, BB, AB, exposure-only, first-part normalisation), with whole-insert splits and with stops and cooling equalised. No document read reports any accuracy figure for a fixed-condition test cut, and none tests transfer to unseen speeds.
2. **A test of contradictory, untested industrial assertions.**
   - Fanuc asserts, without data, that a fixed test condition improves accuracy.
   - Okuma asserts that references from test processing do not transfer to other conditions, and claims versatility from a two-speed comparison without references.
   - CN113601264A and US20080161959A1 assert that reference curves are impractical for small batches.

   S-C can be framed as the first quantitative test of these claims. A negative result would be publishable too.
3. **A measured cost.** None of the patents quantifies the cycle time, sacrificial material or wear added by the diagnostic cut. Werthwein says only "one revolution". Pairing that cost with the information gain, as accuracy per second of diagnostic cutting, is open.
4. **Secondary hypotheses that still look open.** The first is an Okuma-style invariance test across the two speeds, used as a continuous VB feature rather than a binary flag. The second is a comparison against condition-invariant passive features (the Battelle wear index; Kte-type ploughing intercepts as in US20080161959A1, CN113601264A and Moriwaki). Both are strong baselines that the study must include, or a reviewer will say the B cut is unnecessary.

**Required framing change.** Present S-C as an *evaluation* of a known diagnostic strategy (reference-condition test cuts), not as a proposal of one. Cite Okuma, Fanuc, Avantec/Werthwein, CN113601264A and Ricoh as the mechanism's prior art.

## 5. Remaining gaps and next steps

- Read the Szecsi 1998 abstract or full text through a legal route (library access). A diagnostic action on a lathe at a "fixed pressing depth" could be close prior art. It is SNIP only now.
- Read the Avantec EP4121826A1 claims as granted or amended, and check DE102022209160A1's family link to WO2023036828A1. Both are UNKNOWN now.
- Read the Honda JPH04159060A and Fanuc JPH0854915A full text (abstract only so far). Run a native-language J-PlatPat search (試し加工, 基準加工条件, 摩耗量 推定), which this session could not do.
- Run a CNIPA or native-Chinese full-text search for 试切 + 后刀面磨损 + 转速, beyond the one WebSearch.
- Repeat a Google Patents or Espacenet full-text search of descriptions once access returns. DEPATISnet text search covers only title, abstract and claims.
- KR101867136B1 (cites Okuma) has an empty abstract in DEPATISnet. Its content is UNKNOWN.
