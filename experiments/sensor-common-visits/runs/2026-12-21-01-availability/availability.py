"""Selective sensor availability on prespecified held-insert histories, no fitted data."""
import csv
import sys
from collections import Counter
from itertools import combinations, product
from math import comb
from pathlib import Path
from statistics import fmean

VISITS = tuple(range(8))
TOOLS = (-1, 0, 1)
PROFILES = ("rise2", "rise4", "rise6", "rise8", "flat", "fall6", "hump", "jump")
CHANNELS = ("copy", "constant", "late_only")
METRICS = ("v_all", "v_seen", "opt_seen", "naive", "paired", "selection", "fallback", "complete")
TOL = 1e-10  # micrometres


def predictions(profile, speed, probe, tool, channel):
    """Return the fixed target and two estimates in integer micrometres."""
    for i in VISITS:
        vb = 50 + 20 * i + 3 * speed + tool
        d = 6 + speed + tool
        ramp = {"flat": 0, "fall6": d * (7 - i), "hump": d * min(i, 7 - i),
                "jump": 4 * d if i >= 6 else 0}
        extra = (int(profile[-1]) + speed + tool) * i if profile.startswith("rise") else ramp[profile]
        err = 12 + 2 * speed + tool - 2 * (probe == "B") + extra
        bonus = {"copy": 0, "constant": 6, "late_only": err if i >= 6 else 0}[channel]
        assert err >= bonus >= 0
        yield vb, vb + err, vb + err - bonus


def scores(rows, keep):
    v = [abs(y - a) for y, a, b in rows]
    o = [abs(y - b) for y, a, b in rows]
    full = fmean(v)
    fallback = full - fmean(o[i] if i in keep else v[i] for i in VISITS)
    complete = full - fmean(o)
    if not keep:
        return full, None, None, None, None, None, fallback, complete
    vs, os = (fmean(e[i] for i in keep) for e in (v, o))
    naive, paired = full - os, vs - os
    assert abs(fallback - len(keep) * paired / 8) < TOL
    return full, vs, os, naive, paired, naive - paired, fallback, complete


def masks(scheme, tool):
    if scheme == "all":
        return [VISITS]
    if scheme == "loss_one":
        return [() if tool == 1 else VISITS]
    if scheme == "loss_all":
        return [()]
    k = int(scheme[-1])
    if scheme.startswith("last"):
        return [VISITS[:-k]]
    if scheme.startswith("first"):
        return [VISITS[k:]]
    return list(combinations(VISITS, 8 - k))


def average(values):
    return None if None in values else fmean(values)


def summarize(histories, scheme, channel):
    """Uniform masks average within insert. Three equally weighted inserts per speed."""
    per_tool = []
    coverage = []
    for j, rows in zip(TOOLS, histories, strict=True):
        options = masks(scheme, j)
        masks_scored = [scores(rows, kept) for kept in options]
        for kept, values in zip(options, masks_scored, strict=True):
            if channel == "copy":
                assert values[6] == values[7] == 0 and values[4] in (0, None)
            if channel == "constant" and kept:
                assert abs(values[4] - 6) < TOL
        stats = [average(col) for col in zip(*masks_scored)]
        if scheme.startswith("uniform"):
            assert abs(stats[5]) < TOL
            assert abs(stats[4] - stats[-1]) < TOL
        per_tool.append(stats)
        coverage.append([fmean(sum(i in m for i in group) for m in options)
                         for group in (VISITS, VISITS[:6], VISITS[6:])])
    counts = [sum(col) for col in zip(*coverage)]
    lost = sum(c[0] == 0 for c in coverage)
    mean = [average(col) for col in zip(*per_tool)]
    assert (mean[4] is None) == bool(lost)
    return per_tool, counts + [lost], mean


def null_tail(histories, k):
    """Exact tail for independent uniform omissions in each insert. Integer scale."""
    n = 8 - k
    totals = Counter({0: 1})
    for rows in histories:
        errors = [abs(y - v) for y, v, _ in rows]
        weights = Counter(n * sum(errors) - 8 * sum(errors[i] for i in kept)
                          for kept in combinations(VISITS, n))
        previous, totals = totals, Counter()
        for x, a in previous.items():
            for y, b in weights.items():
                totals[x + y] += a * b
    assert sum(totals.values()) == comb(8, k) ** 3
    assert sum(x * count for x, count in totals.items()) == 0
    scale = 3 * 8 * n
    hits = sum(count for x, count in totals.items() if x >= 5 * scale)
    return hits, sum(totals.values()), min(totals) / scale, max(totals) / scale


def save(out, name, fields, rows):
    with (out / name).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(rows)


def mm(values):
    return ["" if x is None else format(x / 1000, ".12f") for x in values]


def main(out):
    by_speed, tails, visits = [], [], []
    schemes = ["all", *(f"{m}{k}" for k in (1, 2, 3) for m in ("last", "first", "uniform")),
               "loss_one", "loss_all"]
    for profile, speed, probe, channel in product(PROFILES, (0, 1), "AB", CHANNELS):
        key = [profile, ("low", "high")[speed], probe]
        histories = [list(predictions(profile, speed, probe, j, channel)) for j in TOOLS]
        if channel == "copy":
            for k in (1, 2, 3):
                hits, total, low, high = null_tail(histories, k)
                tails.append(key + [k, hits, total] + mm([low, high]))
        for j, rows in zip(TOOLS, histories, strict=True):
            for i, row in enumerate(rows, 1):
                visits.append(key + [channel, j, i] + list(row))
        for scheme in schemes:
            individual, coverage, group = summarize(histories, scheme, channel)
            components = [x for stats in individual for x in stats[3:7]]
            by_speed.append(key + [channel, scheme] + coverage + mm(group + components))
    prefix = ["profile", "speed", "probe"]
    save(out, "visits.csv", prefix + ["channel", "insert", "visit", "vb_um", "v_um", "opt_um"], visits)
    headings = prefix + ["channel", "mask", "seen_24", "early_18", "late_6", "lost_inserts"]
    headings += [name + "_mm" for name in METRICS]
    headings += [f"{metric}_{j}_mm" for j in TOOLS for metric in METRICS[3:7]]
    save(out, "scores.csv", headings, by_speed)
    save(out, "uniform.csv", prefix + ["lost_each", "at_least_5um", "total", "min_mm", "max_mm"], tails)
    print(f"{len(visits)} predictions, {len(by_speed)} speed rows, {len(tails)} exact tails")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
