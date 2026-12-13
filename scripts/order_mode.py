"""First bending mode versus spindle orders during an ideal constant-speed probe.

Use constant surface speed and a uniform, unloaded Euler-Bernoulli beam with a
clamped root and a constant radial spring at the free tip. This is a geometric
sensitivity calculation. No operating instructions or measured vibration data.
"""
import csv
import json
from math import cos, cosh, pi, sin, sinh, sqrt
from pathlib import Path

# Li et al., 10.3390/app132312611, Tables 1-2, Fig. 9, section 5.
# Use shaft length as effective span and 1080 rpm ONLY at the largest diameter.
# The paper tested fixed RPM. This hypothetical model omits axial preload.
D0, L, E, RHO = 0.022, 0.215, 200e9, 7850
ROT_HZ, NYQUIST_HZ = 1080 / 60, 3200 / 2
SPRINGS = (0, 100000, 600000, 1400000)  # N/m
BANDS = (0.01, 0.02, 0.05)
BUFFER = 0.005  # absolute uncertainty in order-to-mode ratio, illustrative
PANEL = Path("experiments/reference-speed-rpm/runs/2026-12-12-01-rotation/rotation.json")


def require(value, message):
    if not value:
        raise ValueError(message)


def ranges():
    edges = json.loads(PANEL.read_text(encoding="utf-8-sig"))["matched"]["edges"]
    require(len(edges) == 3, "expected three public ranges")
    ratios = {"equal": 1.0}
    for edge, count in zip(("CT017", "CT018", "CT019"), (14, 15, 20)):
        item = edges[f"{edge}/{edge}_1"]
        require(item["rows"] == item["diameters_available"] == count, "incomplete range")
        lo, hi = [d - 2 * 1.6 for d in item["material_mm"]]  # C55, finished diameter in mm
        for d, rpm in zip((hi, lo), item["rpm"]):
            require(abs(230000 / (pi * d) - rpm) < 1e-8, "RPM reconstruction failed")
        ratios[edge] = lo / hi  # reuse only the fractional change on the model shaft
    ratios["wide"] = 12 / 22  # stress case, not an observed final measurement
    return ratios


def first_mode(r, stiffness):
    diameter = D0 * r
    area = pi * diameter**2 / 4
    inertia = pi * diameter**4 / 64
    spring = stiffness * L**3 / (E * inertia)

    def characteristic(z):
        return (1 + cos(z) * cosh(z)
                + spring * (sin(z) * cosh(z) - cos(z) * sinh(z)) / z**3)

    lo, hi = 1.8, 4.0  # bracket free-tip through pinned-tip fundamental
    require(characteristic(lo) > 0 > characteristic(hi), "first mode bracket")
    for _ in range(55):
        mid = (lo + hi) / 2
        if characteristic(mid) > 0:
            lo = mid
        else:
            hi = mid
    z = (lo + hi) / 2
    require(abs(characteristic(z)) / (1 + spring) < 1e-11, "root residual")
    return z**2 * sqrt(E * inertia / (RHO * area)) / (2 * pi * L**2)


def separation(q0, q1):
    """Minimum absolute detuning over the continuous interval, including both ends."""
    return max(0.0, 1.0 - q1, q0 - 1.0)


def calculate():
    rows = []
    for label, r in ranges().items():
        require(12 / 22 <= r <= 1 and 48 * ROT_HZ / r < NYQUIST_HZ, "invalid order range")
        for spring in SPRINGS:
            initial = first_mode(1, spring)
            final = first_mode(r, spring)
            # The mode may reverse direction. D times the mode frequency is monotone.
            values = []
            for i in range(65):
                x = 1 - (1 - r) * i / 64
                values.append(initial / (x * first_mode(x, spring)))
            require(all(a <= b + 1e-12 for a, b in zip(values, values[1:])), "ratio reversal")
            require(1 - 1e-12 <= values[-1] <= r**-2 + 1e-12, "envelope failure")
            if spring == 0:
                require(abs(final / initial - r) < 1e-12, "cantilever scaling")
            for order in range(1, 49):
                q0 = order * ROT_HZ / initial
                fixed = separation(q0, q0 / r)
                moving = separation(q0, order * ROT_HZ / (r * final))
                envelope = separation(q0, q0 / r**2)
                require(envelope <= moving + 1e-12, "missed exposure in envelope")
                require(r != 1 or abs(fixed - moving) < 1e-12, "equal diameter failed")
                rows.append(dict(panel=label, ratio=r, spring_N_m=spring, order=order,
                                 initial_Hz=initial, final_Hz=final, start_ratio=q0,
                                 fixed_min=fixed, moving_min=moving, envelope_min=envelope))
    return rows


def margin(row, band):
    return min(row["fixed_min"] - band, band - row["moving_min"])


def summary(rows, band):
    counts = {}
    narrow = {}
    for row in rows:
        label = row["panel"]
        cell = counts.setdefault(label, dict(fixed=0, moving=0, added=0, removed=0,
                                              buffered_added=0, envelope=0, low_order_hits=0))
        fixed, moving = row["fixed_min"] <= band, row["moving_min"] <= band
        cell["fixed"] += fixed
        cell["moving"] += moving
        cell["added"] += moving and not fixed
        cell["removed"] += fixed and not moving
        cell["buffered_added"] += margin(row, band) >= BUFFER
        cell["envelope"] += row["envelope_min"] <= band
        cell["low_order_hits"] += moving and row["order"] <= 5
        if label in ("CT017", "CT018"):
            key = row["spring_N_m"], row["order"]
            narrow.setdefault(key, []).append(margin(row, band))
    require(len(narrow) == 192 and all(len(v) == 2 for v in narrow.values()), "missing pairs")
    scores = {key: min(v) for key, v in narrow.items()}
    winner = max(scores, key=scores.get)
    return dict(band=band, per_panel=counts, best_shared_margin=scores[winner],
                best_spring_N_m=winner[0], best_order=winner[1],
                shared_buffered=[[k, n] for (k, n), score in scores.items() if score >= BUFFER])


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="directory for two new files")
    out = parser.parse_args().out
    data = calculate()
    require(len(data) == 960, "incomplete panel")
    findings = [summary(data, width) for width in BANDS]
    out.mkdir(parents=True, exist_ok=True)
    with (out / "clearance.csv").open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=data[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
    with (out / "summary.json").open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(findings, indent=2) + "\n")
