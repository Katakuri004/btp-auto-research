# Printable Bench Recording Templates (Forms P0–P6)

**Protocol:** V3 Flank-Wear Deposit Removal Study ([physical_protocol.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/protocol/physical_protocol.md))  
**Usage:** Print one copy per session/specimen/reader, **or** transcribe identically into read-only locked CSV/spreadsheet templates. **Never delete rows** — retain failed, excluded, OOD, and unreadable corners in the total intake denominator.  
**Role Firewall:** `Grader (G1/G2)` and `Etcher` sheets must **NEVER** be visible to `Reader (R1/R2/R3)` until after all blinded reads are SHA-256 locked!

---

## Form P0 — Pre-Experiment Gate & EHS Sign-Off Cover *(Coordinator)*

| Field | Entry / Checkbox | Date | Initials |
|---|---|---|---|
| Study phase | `[ ] Pilot (10+10+4)` &nbsp; `[ ] Main Track A` &nbsp; `[ ] Main Track B` | | |
| ISO 3685:1993 §8.3 / Annex G verified? | `[ ] YES (library copy inspected)` &nbsp; `[ ] NO — STOP` | | |
| EHS Risk Assessment signed & posted? | `[ ] YES` &nbsp; `[ ] N/A (soft-mech only)` &nbsp; `[ ] NO — STOP etching` | | |
| Supplier SDS at bench + fume hood certified? | `[ ] YES` &nbsp; `[ ] NO — STOP etching` | | |
| Neutralizer + labeled haz-waste drum active? | `[ ] YES` &nbsp; `[ ] NO — STOP etching` | | |
| **HF explicitly excluded?** | `[ ] CONFIRMED (NO HF on premises)` | | |
| Blinding key escrow location & seed ID | Location: `_____________________` &nbsp; Seed: `____________` | | |
| Supervisor sign-off to begin session | Signature: `___________________________` | | |

---

## Form P1 — Specimen Eligibility, Provenance & 4-Tier Control Assignment *(Coordinator + Grader)*

**Batch / Bar Lot / MTC ID:** `____________________` &nbsp;&nbsp; **Workpiece Alloy & Measured Hardness (HV/HRC):** `____________________`  
**Insert ISO Designation (Turning ONLY — verify NOT milling!):** `____________________` &nbsp;&nbsp; **Grade / Coating / Lot:** `____________________`  
**Coolant Regime:** `____________________` &nbsp;&nbsp; **Fixed `f` (mm/rev) / `a_p` (mm):** `________ / ________` &nbsp;&nbsp; **Track:** `[ ] A (fresh)` &nbsp; `[ ] B (retired)`

| `insert_id` (cluster!) | Corner (`A/B/C/D`) | Track Source & `Vc` (m/min) | Fresh `p_j` Img? (Y/N) | Wear Mode Valid? (Y/N) | Zone B $W_0$ Est. (mm) | Notch / Chipping? (Y/N) | OOD Flag? (`State 4`) | Assigned `control_tier` (`Dep` / `T1` / `T2` / `T3*` / `T4`) | Subsets (`Soft` / `W2` / `3D` / `EDS`) | Eligible? (Y/N) / Reason |
|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |

*\*Reminder: `T3` (artificially ground land) is supplementary diagnostic ONLY — NEVER pooled with `T1/T2`! `T4` (unused insert/corner) is coating-integrity/gross-damage check ONLY — NEVER primary causal contrast!*

---

## Form P2 — Optical Calibration, Session Metadata & Check-Landmark Registration Log *(Coordinator)*

**Session ID:** `______________` &nbsp;&nbsp; **Date:** `____-__-__` &nbsp;&nbsp; **Operator:** `__________` &nbsp;&nbsp; **Instrument / Objective / NA:** `____________________`  
**Lighting Mode & Intensity Setting:** `____________________` &nbsp;&nbsp; **Stage Micrometer Serial ID & Cert. Date:** `____________________`  
**Ambient Temp (°C) / RH (%):** `______ / ______` &nbsp;&nbsp; **Fixture ID & Clamp Torque:** `____________________` &nbsp;&nbsp; **Reg. Gate `G` (µm):** `______` *(prov. 5.0)*

### A. Pre- and Post-Session Scale Calibration

| Check Timing | Time (HH:MM) | Reticle Span (µm) | Measured Span (px) | Scale `s` (µm/px) | Drift vs. Pre (%) | Within Spec? (Y/N) | Notes / Retake? |
|---|---|---:|---:|---:|---:|:---:|---|
| **Pre-session** | | | | | `—` | | |
| **Mid-session** *(opt.)* | | | | | | | |
| **Post-session** | | | | | | | |

### B. Pair Registration & Held-Back Check-Landmark Residual Log

| Pair ID (`insert_corner`) | `W0` File Hash (first 8) | `W1*` File Hash (first 8) | `W2` File Hash (if any) | Remounts (`k`) | Unworn Fiducials Used | Held-Back Check Residual (µm) | $\le$ Gate `G`? (Y/N) | Status (`OK` / `registration_failure`) |
|---|---|---|---|---:|---|---:|:---:|---|
| | | | | | | | | |
| | | | | | | | | |
| | | | | | | | | |
| | | | | | | | | |
| | | | | | | | | |
| | | | | | | | | |
| | | | | | | | | |
| | | | | | | | | |

---

## Form P3 — Pre-Treatment Deposit Grading Sheet *(Non-Reader Graders `G1` / `G2` ONLY — DO NOT SHOW TO READERS!)*

**Grader ID:** `[ ] G1` &nbsp; `[ ] G2` *(overlap ≥20%)* &nbsp;&nbsp; **Session Date:** `____-__-__` &nbsp;&nbsp; **Blind Image Batch ID:** `______________`  
**Guard Margin `g_q` around `p_j` and `q_j`:** `±15 µm` *(provisional — update to `max(15 µm, 2×u_edge)` post-pilot)*

**Zone Codes:** `Z1` = overhanging `p_j` · `Z2` = interior wear land · `Z3` = **straddling `p_j ± g_q` or `q_j ± g_q`** · `Z4` = trailing flank (`> q_j + g_q`)  
**Tier Rule Reminder:** Any speck intersecting `p_j ± g_q` or `q_j ± g_q` (`Z3` = YES) **disqualifies** the corner from `T1` and `T2`, even if $f_{\mathrm{dep}} \le 5\%$!

| `insert_corner` | Pre-Img ID | Est. `f_dep` (%) | Dominant Zone (`Z1–Z4`) | Hits `p_j ± g_q`? (Count/11) | Hits `q_j ± g_q`? (Count/11) | Glare / Unreadable? (Y/N) | Provisional Tier (`Dep` / `T1` / `T2` / `Excl.`) | Apparent Visual Type (`BUE` / `BUL` / `Smear` / `None`) | Comments |
|---|---|---:|:---:|---:|---:|:---:|---|---|---|
| | | | | | | | | | |
| | | | | | | | | | |
| | | | | | | | | | |
| | | | | | | | | | |
| | | | | | | | | | |
| | | | | | | | | | |
| | | | | | | | | | |
| | | | | | | | | | |
| | | | | | | | | | |
| | | | | | | | | | |

**Dual-Grader Reconciliation (Coordinator, after both complete):** Overlap `n = ____` · Agreement on Tier: `____ / ____` · Cohen's $\kappa$: `______` · Disagreements escalated to consensus log? `[ ] YES`

---

## Form P4 — Blinded Fixed-Station Reading Sheet *(Readers `R1` / `R2` / `R3` ONLY — Intermixed Blind Block!)*

**Reader ID (anonymized):** `________` &nbsp;&nbsp; **Block ID:** `____________` &nbsp;&nbsp; **Date:** `____-__-__` &nbsp;&nbsp; **Tool:** `[ ] Manual` &nbsp; `[ ] Semi-auto (reviewed)`  
**Reading Rule:** Mark `p_j` **once per registered pair** on the reference datum layer; click `q_j` at **11 fixed normal stations** (`j=0..10`, 10% spacing across Zone B). Leave occluded stations **BLANK** (mark `X` — NEVER interpolate!).

**7-State Outcome Codes (record EXACTLY ONE per image):**  
`S1` = `fully_measurable_wear_land` (11/11) · `S2` = `partially_obscured_wear_land` (1–10/11) · `S3` = `completely_unreadable_boundary` (0/11) · `S4` = `registration_failure` · `S5` = `incomplete_deposit_removal` *(post-unblind confirm)* · `S6` = `treatment_damage` *(post-unblind confirm)* · `S7` = `unresolved_measurement_state`

| `blind_img_id` | Pair Ref (`p_j` locked? Y/N) | `j0` | `j1` | `j2` | `j3` | `j4` | `j5` | `j6` | `j7` | `j8` | `j9` | `j10` | Readable (`/11`) | Outcome (`S1–S7`) | Perceived Cue? (`None`/`Pre`/`Post`/`Uncertain`) | Start–End Time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|---|---:|
| | | | | | | | | | | | | | `/11` | | | |
| | | | | | | | | | | | | | `/11` | | | |
| | | | | | | | | | | | | | `/11` | | | |
| | | | | | | | | | | | | | `/11` | | | |
| | | | | | | | | | | | | | `/11` | | | |
| | | | | | | | | | | | | | `/11` | | | |
| | | | | | | | | | | | | | `/11` | | | |
| | | | | | | | | | | | | | `/11` | | | |
| | | | | | | | | | | | | | `/11` | | | |
| | | | | | | | | | | | | | `/11` | | | |

**Units:** Record raw pixel coordinates `(x_px, y_px)` in digital log, or calibrated `w_j (µm)` if reading directly on calibrated software. **Post-block SHA-256 Lock:** `____________________` &nbsp; **Reader attestation (no cross-talk):** `__________`

---

## Form P5 — Stepwise Deposit Removal & Verification Log *(Etcher / `SEM-Tech` ONLY — EHS Approved!)*

**Batch / Tray ID:** `____________` &nbsp;&nbsp; **Date:** `____-__-__` &nbsp;&nbsp; **Etcher ID:** `________` &nbsp;&nbsp; **Fume Hood ID:** `________`  
**Approved Reagent & Conc. *(post-EHS only — leave blank until signed!)*:** `____________________` &nbsp;&nbsp; **Temp (°C):** `____` &nbsp;&nbsp; **Per-Cycle Step:** `__________`  
**Neutralization & Haz-Waste Drum ID:** `____________________` &nbsp;&nbsp; **Soft-Mech Stylus Material (if used):** `____________________`

| `insert_corner` | Control Tier (`Dep`/`T1`/`T2`/`T3*`/`T4`) | Tray Slot (interleaved) | Soft-Mech Pre-Pass? (Y/N, Result) | Cycle 1: Post `f_dep`% / `q_j` hits | Cycle 2: Post `f_dep`% / `q_j` hits | Cycle 3: Post `f_dep`% / `q_j` hits | `W2` Extra Cycle? (Y/N) | Stop Reason (`Clear`/`2-step flat`/`Max 3`/`Damage`) | Visible Damage? (Blister/Chip/Stain) | 3D / SEM-EDS? (`Sa`, `Co/W`, `Fe/Cr/O` file ref) |
|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |

**Batch Safety Check:** PPE worn? `[ ]` · Spent reagent neutralized & bottled (zero drain disposal)? `[ ]` · Tier 4 corner intact? `[ ] YES / [ ] NO — HALT!`

---

## Form P6 — Failure, Quarantine, OOD & Missingness Register *(Coordinator — Mandatory Complete Denominator)*

**Rule:** Every recruited specimen that does **not** achieve `S1 (fully_measurable_wear_land)` **MUST** appear below — **never drop silently!**

**Failure Codes:** `F_MAN` = manifest/pairing mismatch · `F_CAL` = calibration/drift out of spec · `F_FOC` = focus/blur/glare failure · `F_DAT` = datum/registration failure (`>G`) · `F_RES` = incomplete deposit removal (post max 3 cycles) · `F_DMG` = suspected/confirmed treatment damage (coating/Co-leach/chip) · `F_OOD` = out-of-distribution (`State 4`) · `F_OBS` = occluded/unreadable boundary (`MNAR`) · `F_CON` = unresolvable reader disagreement

| Date | `insert_corner` | Tier | Workflow Step # (1–18) | Outcome (`S2–S7`) | Failure Code (`F_*`) | Op. Rule State (`3`/`4`/`5`) | Root-Cause Description | Recoverable? (Recapture?) | Final Disposition (`Retained-Bound` / `Quarantined`) | Initials |
|---|---|---|---:|:---:|:---:|:---:|---|:---:|---|---|
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |
| | | | | | | | | | | |

**Intake Denominator Reconciliation:** Total Recruited `N_rec = ____` &nbsp;=&nbsp; `S1 (complete): ____` + `S2 (partial): ____` + `S3 (unreadable): ____` + `S4 (reg. fail): ____` + `S5 (incomp. rem.): ____` + `S6 (damage): ____` + `S7 (unresolved): ____` &nbsp; (`OOD excl.: ____`)
