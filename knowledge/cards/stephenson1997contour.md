# Stephenson, Jen and Lavine on transient tool temperature

- **Reference** D. A. Stephenson, T.-C. Jen and A. S. Lavine (1997). Cutting Tool Temperatures in Contour Turning: Transient Analysis and Experimental Verification. *Journal of Manufacturing Science and Engineering* 119(4A), 494–501. [DOI](https://doi.org/10.1115/1.2831179).
- **Access** FULLTEXT via the [university repository](https://hdl.handle.net/10210/14851). See [C123–C124](../CLAIMS.md).
- **Process and type** Turning. Analytical transient model and cutting experiments.

## Experimental setup

Facing changed speed with radius. A step in the outside diameter changed depth of cut. The paper covers steel and aluminium. See §3, Figs. 3–4 and Table 1. The endpoint was average tool–chip interface temperature. A VB criterion does not apply. Machine, holder, hardness, exact insert specification, complete Vc, f and ap settings and cooling details for transfer to our setup are UNKNOWN in this extraction.

## Data

A tool–work thermocouple measured interface temperature and a piezoelectric dynamometer measured cutting forces (§3, p. 497). Counts of distinct inserts, independent histories, acquisition rates and public trace availability are UNKNOWN.

## Method and evaluation

The authors modelled a rectangular insert with a succession of heat flux steps and a changing source area. They compared thermal predictions with measured histories under two underside boundary conditions (§4 and conclusions). The predictions bracketed measurements in the comparisons described there. The span is a model sensitivity check. It supplies no statistical uncertainty interval for our lathe.

No supervised split or learned features apply. Reuse of windows in training and testing is inapplicable. Independent replication, code availability and a numerical error bound for a constant-speed pause comparison are UNKNOWN.

## Assessment

**Relevance 2/3.** The study motivates recording how the cut develops over time. It cannot supply a thermal time constant, a vibration response or a wear change for our inserts. Their input and contact area vary. In [our screen](../../experiments/thermal-history-equivalence/runs/2026-12-19-01-pause/REPORT.md) the input during contact is fixed and the pause moves. Check the recorded histories before pooling nominally matched visits.

**Follow-up.** Extract the machine and cutting-condition table if a quantitative temperature comparison is proposed. Check the underside boundary condition against actual clamping first.
