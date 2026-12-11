"""Independently reproduce the frozen synthetic spectral-window control."""

import cmath
from itertools import combinations
import math


SAMPLE_RATE = 2400
RPMS = (750, 1200, 1800)
PHASES = tuple(k * math.pi / 2 for k in range(4))
FREQUENCIES = tuple(137.25 + 2.75 * k for k in range(12))
COUNTS = tuple(16 * 60 * SAMPLE_RATE // rpm for rpm in RPMS)
COMMON_COUNT = 1280


def nearest_bin_peak(frequency, phase, count):
    bin_number = round(count * frequency / SAMPLE_RATE)
    weights = [0.5 * (1 - math.cos(math.tau * i / count)) for i in range(count)]
    terms = [
        weight * math.sin(math.tau * frequency * i / SAMPLE_RATE + phase)
        * cmath.exp(-1j * math.tau * bin_number * i / count)
        for i, weight in enumerate(weights)
    ]
    coefficient = complex(math.fsum(x.real for x in terms), math.fsum(x.imag for x in terms))
    return 2 * abs(coefficient) / math.fsum(weights)


def reproduce():
    cells = []
    for frequency in FREQUENCIES:
        for phase in PHASES:
            peaks = [nearest_bin_peak(frequency, phase, count) for count in COUNTS]
            common = [nearest_bin_peak(frequency, phase, COMMON_COUNT) for _ in RPMS]
            for i, j in combinations(range(len(RPMS)), 2):
                equal_contrast = abs(peaks[i] - peaks[j])
                common_contrast = abs(common[i] - common[j])
                increase = 100 * (equal_contrast - common_contrast)
                cells.append((increase, frequency, phase, RPMS[i], RPMS[j], common_contrast))

    on_bin_error = max(
        abs(nearest_bin_peak(60 * SAMPLE_RATE / count, phase, count) - 1)
        for count in COUNTS for phase in PHASES
    )
    assert COUNTS == (3072, 1920, 1280)
    assert len(cells) == 144
    assert on_bin_error <= 1e-8
    assert max(cell[-1] for cell in cells) <= 1e-8
    print("Counts:", COUNTS, "grid cells:", len(cells))
    print("On-bin error:", on_bin_error, "max common contrast:", max(cell[-1] for cell in cells))
    print("Max (percentage points, Hz, phase rad, RPM A, RPM B, common contrast):", max(cells))


if __name__ == "__main__":
    reproduce()
