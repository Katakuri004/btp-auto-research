# Kaye on spindle speed changes during finish turning

- **Reference** John England Kaye (September 1993). *Predicting Flank Wear in Finish Turning using Spindle Speed Change*. PhD thesis, University of Manitoba. [Institutional full text](https://mspace.lib.umanitoba.ca/server/api/core/bitstreams/c2620e56-71c2-4df5-81f8-c2a9e050bbca/content), title page.
- **Access** FULLTEXT. See [C127–C128](../CLAIMS.md).
- **Process and type** Finish turning. Primary experiments and modelling.

## Experimental setup

Dry cutting on a 3 hp lathe with heat-treated mild steel. Across six sessions the listed nominal speeds are 660, 1160 and 2300 rev/min, f values 0.0457, 0.0601 and 0.0810 mm/rev, and ap values 0.50, 0.75 and 1.00 mm (§§5.2–5.3, Table 5.1). Use the listed combinations only. Actual Vc in m/min, lot, hardness, holder, insert grade and geometry are UNKNOWN in this extraction.

The author removed the tool for enlarged photographic readings of flank wear (§5.2). Runs continued until the depth could no longer be maintained or the tool failed. An equivalent numerical limit for our mean VB is UNKNOWN.

## Data and method

An optical encoder captured small fluctuations around the nominal spindle speed. The model used initial wear and successive measured speed changes (§§3.4–3.5 and 6.1). The variable-feed extension at the end of chapter 5 was simulated. Independent insert count, sample rate, public data and code availability are UNKNOWN.

## Evaluation

The response was flank wear. A split by physical insert, speed-only baseline, uncertainty bounds and performance at an unseen speed on an unseen machine are UNKNOWN. **Leakage risk UNKNOWN.** Sequential observations from a session share a tool history. The number of sessions alone cannot establish independent validation.

## Assessment

**Relevance 2/3.** Rotation under load could itself carry information on wear. This complicates interpretation of a model that uses the measured RPM as an input. The proposed study assigns a probe speed and estimates mean VB across held-out production speeds. Retain both the speed command and independent measurement, then check how much the measured channel adds on the same visits.

**Follow-up.** Verify physical insert reuse and whether initialization requires a measured width unavailable to our model before considering a reproduction.
