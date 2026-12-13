# gavahian2023current

Gavahian, Atefeh and Mechefske, Chris K. (2023), *Motor Current-Based Degradation Modeling for Tool Wear Hybrid Prognostics in Turning Process*. Machines 11(8), 781. [DOI](https://doi.org/10.3390/machines11080781)

**FULLTEXT** · Primary turning prognostics study. [Publisher article](https://www.mdpi.com/2075-1702/11/8/781), especially §§1, 4–5, Figs. 3 and 10–15 and Table 2.

## Signals and labels

Section 4 describes sub-spindle motor current and speed from an industrial FANUC control and SERVO VIEWER. T3636 and T5454 correspond to different operations. The authors isolate air-cut and engaged portions, suppress frequencies linked to the air cut and examine odd and even harmonic distortion. The file-saving interval of two minutes is a storage interval. Waveform sample rate, Vc, f, ap, workpiece, coolant, insert geometry and individual insert count are UNKNOWN from the inspected passages.

## Evaluation and unresolved counts

- The degradation model uses a signal-based threshold and remaining cycles. The reported C = 0.3 in §4 is on a modeled path. It is unsafe to give this number mm units. The authors model degradation with geometric Brownian motion and a transformer (C84).
- Section 4 first describes 32 sets over 32 days including 29 for T5454, and later reports 27 training paths and nine validation/test paths. Section 5 says 36 sets (C85). The mapping is UNKNOWN. Neither a physical insert-held-out comparison nor the independence of a replacement versus a position adjustment can be established here.
- No verified open waveform release from the data availability statement. Seek the path-to-insert map, time-only baseline, cutoff selection and optical labels. The mechanism is relevant to controller feasibility. Confirmation of mean VB prediction remains open.
