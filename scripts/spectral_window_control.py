"""Compare one nearest-bin feature on predeclared synthetic window lengths."""

from itertools import combinations, product
import json
from math import cos, hypot, pi, sin


SAMPLE_RATE = 2400
REVOLUTIONS = 16
RPM = (750, 1200, 1800)
COMMON_LENGTH = 1280


def peak_at_nearest_bin(frequency, phase, length):
    bin_index = round(frequency * length / SAMPLE_RATE)
    real = imaginary = weight_sum = 0.0
    for index in range(length):
        angle = 2 * pi * index / length
        weight = 0.5 * (1 - cos(angle))
        value = sin(2 * pi * frequency * index / SAMPLE_RATE + phase) * weight
        real += value * cos(bin_index * angle)
        imaginary += value * sin(bin_index * angle)
        weight_sum += weight
    return 2 * hypot(real, imaginary) / weight_sum


def run():
    lengths = [REVOLUTIONS * 60 * SAMPLE_RATE // rpm for rpm in RPM]
    frequencies = [137.25 + 2.75 * index for index in range(12)]
    phases = [index * pi / 2 for index in range(4)]
    count = 0
    largest = (-1, ())
    maximum_common_contrast = 0.0
    for frequency, phase in product(frequencies, phases):
        amplitudes = [peak_at_nearest_bin(frequency, phase, length) for length in lengths]
        common_amplitudes = [peak_at_nearest_bin(frequency, phase, COMMON_LENGTH) for _ in lengths]
        for first, second in combinations(range(len(RPM)), 2):
            equal_revolution_contrast = abs(amplitudes[first] - amplitudes[second])
            common_contrast = abs(common_amplitudes[first] - common_amplitudes[second])
            contrast_increase = 100 * (equal_revolution_contrast - common_contrast)
            maximum_common_contrast = max(maximum_common_contrast, common_contrast)
            if contrast_increase > largest[0]:
                largest = (contrast_increase, (frequency, phase, RPM[first], RPM[second]))
            count += 1
    on_bin = 80 * SAMPLE_RATE / COMMON_LENGTH
    on_bin_error = abs(peak_at_nearest_bin(on_bin, 0.0, COMMON_LENGTH) - 1)
    if lengths != [3072, 1920, 1280] or count != 144:
        raise RuntimeError("Synthetic grid differs from the frozen design")
    if max(on_bin_error, maximum_common_contrast) > 1e-8:
        raise RuntimeError("Synthetic amplitude control failed")
    return {
        "lengths_samples": lengths,
        "cells": count,
        "max_contrast_increase": largest[0],
        "max_cell_frequency_phase_rpm_pair": largest[1],
        "max_common_contrast": maximum_common_contrast,
        "on_bin_error": on_bin_error,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
