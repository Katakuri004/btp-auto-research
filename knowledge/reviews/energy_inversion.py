"""Single published verification setting, Zhao et al. (2020), p. 389.
https://tnuaa.nuaa.edu.cn/njhkhten/article/pdf/202003005
The inverse check and rounding stress are our own. No fitted parameters.
"""
from itertools import product
import json
from statistics import median


# Numerical inputs in the original empirical units. See C77-C79.
CALIBRATION_VB = (0.0830, 0.1025, 0.1135, 0.1285, 0.1390, 0.1400, 0.1410, 0.1445,
                  0.2495, 0.1605, 0.1700, 0.1960, 0.2035, 0.2065, 0.2095, 0.2155)
COEFF = (0.0950, -0.2894, 0.0424, 0.4543, 2.6144)
AP, FEED, RPM = 0.9, 0.23, 720
REFERENCE = 0.1420  # mm
ENERGY, TABULATED = 2.4637, 2.5860  # J/mm³
HALF = 0.00005  # half the last digit in each four-decimal input
LIMIT = 0.010  # illustrative mm
TOL = 1e-10


def forward(vb, coefficients):
    b, c, x, y, z = coefficients
    return b * AP**c * FEED**x * RPM**y * (1 + vb)**z


def inverse(energy, coefficients):
    return (energy / forward(0, coefficients)) ** (1 / coefficients[-1]) - 1


def ends(value):
    return value - HALF, value + HALF


def span(values):
    return [min(values), max(values)]


def absolute(interval):
    lo, hi = interval
    return [max(0, lo, -hi), max(abs(lo), abs(hi))]


def analyze():
    corners = list(product(*map(ends, COEFF)))
    direct = forward(REFERENCE, COEFF)
    forward_range = span([forward(v, c) for c in corners for v in ends(REFERENCE)])
    if forward_range[0] > TABULATED + HALF or forward_range[1] < TABULATED - HALF:
        raise ValueError("Displayed forward value incompatible with rounding model")
    for c in corners + [COEFF]:
        if c[0] <= 0 or c[-1] <= 0 or abs(inverse(forward(REFERENCE, c), c) - REFERENCE) > TOL:
            raise ValueError("Failed positivity or round-trip check")

    # Propagate full independent rounding boxes. Bound the two losses
    # separately, conservatively allowing opposite reference errors.
    vb = inverse(ENERGY, COEFF)
    vb_range = span([inverse(e, c) for c in corners for e in ends(ENERGY)])
    ref_low, ref_high = ends(REFERENCE)
    error_range = absolute([vb_range[0] - ref_high, vb_range[1] - ref_low])
    base = median(CALIBRATION_VB)
    base_range = absolute([base - HALF - ref_high, base + HALF - ref_low])
    gain = [base_range[0] - error_range[1], base_range[1] - error_range[0]]
    if error_range[1] < LIMIT - TOL and gain[0] > TOL:
        outcome = "positive"
    elif error_range[0] > LIMIT + TOL and gain[1] < -TOL:
        outcome = "negative"
    else:
        outcome = "inconclusive"

    return dict(forward_J_mm3=direct, forward_rounding_J_mm3=forward_range,
                predicted_VB_mm=vb, predicted_rounding_mm=vb_range,
                signed_error_mm=vb - REFERENCE, absolute_error_mm=abs(vb - REFERENCE),
                error_rounding_mm=error_range, median_mm=base,
                median_absolute_error_mm=abs(base - REFERENCE), median_error_rounding_mm=base_range,
                gain_bounds_mm=gain, illustrated_limit_mm=LIMIT,
                exact_model_energy_change_percent=[
                    100 * (forward(REFERENCE + s*LIMIT, COEFF) / direct - 1) for s in (-1, 1)],
                measured_vs_forward_percent=100 * (ENERGY/direct - 1),
                outcome=outcome)


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2, allow_nan=False))
