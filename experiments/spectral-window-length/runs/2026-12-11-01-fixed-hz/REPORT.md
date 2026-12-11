# Fixed-Hz feature sensitivity to unequal window durations

## Scope and provenance

This synthetic acquisition check isolates an artifact in a single amplitude feature for the [paired turning proposal](../../../../docs/project-scope.md). The frozen design is in commit `1a226bd601b7f1420ecbaaabb256cc83f748daf8`. The inputs are ideal stationary 1 m/s² peak sinusoids, with frequency and phase specified in the plan. The RPM values set sample counts for the simulation.

## Method and quality checks

Run `python scripts/spectral_window_control.py`. The [script](../../../../scripts/spectral_window_control.py) applies a periodic Hann window and coherent-gain normalization to a single nearest-DFT-bin peak estimate. Each pair uses the same frequency and phase. In the common-duration control the same synthetic input and same sample count produce identical amplitudes by design. The test used Python 3.12.10, no external packages and approximately 0.36 s wall time on CPU with peak memory unmeasured.

## Results

Across 144 cells, the 16-revolution windows contained 3072, 1920 and 1280 samples. The maximum apparent difference was **10.725 percentage points of true amplitude**, at 151 Hz, phase 3π/2 and the 1200/1800 rpm pairing. The common-duration contrast was zero. The on-bin amplitude recovery error was \(3.6 \times 10^{-15}\) of true amplitude. The observed contrast cleared the frozen positive threshold of five percentage points. Independent numerical reproduction is recorded separately in the result review.

## Decision and next action

Use common duration to control resolution differences when comparing this fixed-Hz feature. Test RPM-synchronous order content separately with a tachometer or measured RPM if available. The finite-grid result describes a numerical artifact. Measured spectral effects, sensitivity to wear and the practical pilot duration remain open.
