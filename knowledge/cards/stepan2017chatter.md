# Stepan et al. · Geometry and stability along a turning pass

- **Full reference** Gabor Stepan, Adam K. Kiss, Behnam Ghalamchi, Jussi Sopanen and Daniel Bachrathy (2017). Chatter avoidance in cutting highly flexible workpieces. *CIRP Annals* 66(1), 377–380. [DOI](https://doi.org/10.1016/j.cirp.2017.04.054) · [University-hosted author copy](https://www.mm.bme.hu/~kiss_a/publications/2016_Kiss_CIRP_Ann.pdf). Publication metadata checked at Crossref. The copy has provisional pagination, so locators below use sections and figures.
- **Access** FULLTEXT. Turning, experimental dynamics with numerical modelling. Included as a control-design comparator.

## Experimental setup

The authors used a Doosan Puma 2500Y CNC lathe, an SNMM 12 04 12-PR 4215 insert and a PAFANA hR 111.26 2525 holder on 34CrNiMo6 (measurement section before Fig. 6). Table 1 lists a 363 mm total length and 308 mm cutting length, nominal chip thickness 0.2 mm and 3500 rev/min. The Fig. 7 discussion distinguishes chip widths of 1 and 2 mm. Do not equate these quantities with f or ap without the relevant geometry. Common Vc, hardness, coolant, coating and wear-life criterion are UNKNOWN. No VB target was used in this comparison.

## Data and method

- The text accompanying Fig. 2 describes hammer excitation and a scanning laser Doppler vibrometer. The authors fitted bearing properties to response measurements. A Timoshenko beam finite element model represents the changing section. See the discussion of Fig. 2 and Table 1.
- The experimental section describes a microphone, a piezoelectric accelerometer and laser surface scans. It compares the location of chatter with predicted stability regions (Figs. 6–7). Spectrograms and the traces on the machined surface help locate changes. Sampling rate, number of independent bars, public release and analysis code are UNKNOWN.

## Evaluation

The comparator is the location of observed chatter relative to predicted stable and unstable sections. ML split and prediction leakage are inapplicable. Bearing calibration uses measurements, so agreement with those responses alone cannot count as independent validation. The authors also compare cutting observations at several geometries. No held-out VB error, wear prediction uncertainty or transfer between machines is established.

## Assessment

**Relevance 3/3 for geometry control.** This is prior art for changing workpiece dynamics during turning. It gives a reason to document shoulders, axial position and support compliance before using a uniform-beam shortcut. The authors leave further optimization to later work. Their stability endpoint cannot tell us whether a paired speed change improves mean VB prediction. Keep this as a control in the [order screen](../../experiments/order-mode-crossing/runs/2026-12-14-01-diameter-sweep/basis.md). See C99–C100.
