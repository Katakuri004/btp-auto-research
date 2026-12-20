"""Independent exact audit of q-0006. Run with CPython 3.12, no additional inputs."""
import csv
import json
from fractions import Fraction as Q
from itertools import combinations, product, pairwise
from math import comb
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent
TOOLS = (-1, 0, 1)
RISING = ("rise2", "rise4", "rise6", "rise8")
PROFILES = RISING + ("flat", "fall6", "hump", "jump")
COHORTS = tuple(product(("low", "high"), "AB"))
CHANNELS = ("copy", "constant", "late_only")
MASKS = ("all", "loss_one", "loss_all") + tuple(
    name + k for name, k in product(("last", "first", "uniform"), "123"))
FIELDS = "v_all v_seen opt_seen naive paired selection fallback complete".split()


def table(name, keys, count):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        rows = {}
        for row in csv.DictReader(stream):
            key = tuple(row.pop(k) for k in keys.split())
            assert key not in rows, key
            rows[key] = row
    assert len(rows) == count, name
    return rows


def mean(items):
    return Q(sum(items), len(items)) if items and None not in items else None


def losses(profile, speed, probe, tool):
    # One entire vector of absolute errors, in micrometres.
    s = int(speed == "high")
    growth = s + tool
    if profile in RISING:
        multiplier, shape = int(profile[4:]) + growth, range(8)
    else:
        multiplier = 6 + growth
        shape = {"flat": (0,) * 8, "fall6": range(7, -1, -1),
                 "hump": (0, 1, 2, 3, 3, 2, 1, 0), "jump": (0,) * 6 + (4, 4)}[profile]
    start = (10 if probe == "B" else 12) + 2*s + tool
    return [start + multiplier*x for x in shape]


def availability(mask, tool):
    # Exact inclusion probabilities. The uniform masks have fixed size, so
    # both the numerator and its observed count can be handled algebraically.
    if mask in ("all", "loss_one", "loss_all"):
        return [int(mask == "all" or (mask == "loss_one" and tool != 1))] * 8
    k = int(mask[-1])
    if mask.startswith("uniform"):
        return [Q(8-k, 8)] * 8
    w = [0]*k + [1]*(8-k)
    return w if mask.startswith("first") else w[::-1]


def weighted(x, w):
    return sum(v*p for v, p in zip(x, w, strict=True)) / Q(sum(w))


def score(error, benefit, w):
    total, overall = mean(error), mean(benefit)
    n = sum(w)
    if not n:
        return [total] + [None]*5 + [Q(0), overall]
    seen = weighted(error, w)
    paired = weighted(benefit, w)
    selection = Q(0)
    if n < 8:
        omitted = weighted(error, [1-p for p in w])
        selection = (omitted-seen) * Q(8-n, 8)
    assert total - seen == selection
    return [total, seen, seen-paired, paired+selection, paired,
            selection, paired*Q(n, 8), overall]


def tails(vectors, k):
    # Direct Cartesian enumeration of missing sets across inserts. The sum
    # of lost errors determines whether a duplicate achieves a 5 µm gain.
    choices = [[sum(t) for t in combinations(v, k)] for v in vectors]
    total = sum(map(sum, vectors))
    denominator = 24 * (8-k)
    hits = count = 0
    lo, hi = total, 0
    for a, b, c in product(*choices):
        omitted = a + b + c
        hits += 8*omitted - k*total >= 5*denominator
        count += 1
        if omitted > hi:
            hi = omitted
        if omitted < lo:
            lo = omitted
    assert count == comb(8, k)**3
    return hits, count, Q(8*lo-k*total, denominator), Q(8*hi-k*total, denominator)


def check(rows, key, fields):
    actual = rows.pop(key)
    assert fields.keys() == actual.keys(), key
    peak = Q(0)
    for name, expected in fields.items():
        raw = actual[name]
        if expected is None:
            assert raw == "", (key, name, raw)
        elif name.endswith("_mm"):
            delta = abs(Q(raw) - Q(expected, 1000))
            assert delta <= Q(1, 10**9), (key, name, raw, expected)
            peak = max(peak, delta)
        else:
            assert Q(raw) == expected, (key, name, raw, expected)
    return peak


def audit():
    visits = table("visits.csv", "profile speed probe channel insert visit", 2304)
    scores = table("scores.csv", "profile speed probe channel mask", 1152)
    uniform = table("uniform.csv", "profile speed probe lost_each", 96)
    peak = Q(0)
    results, counts = {}, {}
    for profile, (speed, probe) in product(PROFILES, COHORTS):
        key = (profile, speed, probe)
        v = [losses(*key, t) for t in TOOLS]
        for k in (1, 2, 3):
            h, n, lo, hi = tails(v, k)
            counts[key + (k,)] = h, n
            peak = max(peak, check(uniform, key + (str(k),),
                                  dict(at_least_5um=h, total=n, min_mm=lo, max_mm=hi)))
        for channel in CHANNELS:
            base = key + (channel,)
            improvements = []
            for t, errors in zip(TOOLS, v):
                gains = {"copy": [0]*8, "constant": [6]*8,
                         "late_only": [0]*6 + errors[-2:]}[channel]
                improvements.append(gains)
                for i, (e, b) in enumerate(zip(errors, gains), 1):
                    target = 30 + 20*i + 3*(speed == "high") + t
                    check(visits, base + (str(t), str(i)),
                          dict(vb_um=target, v_um=target+e, opt_um=target+e-b))
            for mask in MASKS:
                weights = [availability(mask, t) for t in TOOLS]
                per_tool = [score(*x) for x in zip(v, improvements, weights)]
                group = [mean(column) for column in zip(*per_tool)]
                attrs = dict(seen_24=sum(map(sum, weights)), lost_inserts=weights.count([0]*8),
                             early_18=sum(sum(w[:6]) for w in weights),
                             late_6=sum(sum(w[6:]) for w in weights))
                attrs.update({f"{f}_mm": value for f, value in zip(FIELDS, group)})
                for t, values in zip(TOOLS, per_tool):
                    for f, value in zip(FIELDS[3:7], values[3:7]):
                        attrs[f"{f}_{t}_mm"] = value
                    if values[4] is None:
                        assert values[6] == 0
                        continue
                    if mask.startswith("uniform"):
                        assert values[5] == 0 and values[4] == values[-1]
                    if channel == "copy" or (channel == "late_only" and mask == "last2"):
                        assert values[4] == values[6] == 0
                    if channel == "constant":
                        assert values[4] == 6
                    if profile == "flat":
                        assert values[5] == 0
                    if profile in RISING + ("fall6",) and mask[:-1] in ("first", "last"):
                        assert (values[5] > 0) == ((profile in RISING) == mask.startswith("last"))
                row_key = base + (mask,)
                results[row_key] = group, tuple(r[5] for r in per_tool)
                peak = max(peak, check(scores, row_key, attrs))
    assert not visits and not scores and not uniform
    print(f"2,304 visits, 1,152 speed rows, 96 exact tails. Largest error {float(peak):.3g} mm")
    return results, counts


def verify_claims(results, counts):
    positive, negative = {}, True
    means, leave_out = [], []
    for profile in RISING:
        values, ranges = [], []
        for speed, probe in COHORTS:
            base = (profile, speed, probe, "copy")
            late, uniform = (results[base + (mask,)][1] for mask in ("last2", "uniform2"))
            contrasts = tuple(x-y for x, y in zip(late, uniform))
            assert min(contrasts) > 0
            values.append(mean(contrasts))
            ranges.extend(mean(pair) for pair in combinations(contrasts, 2))
            print(profile, speed, probe, "inserts", *map(float, contrasts), "mean", float(values[-1]))
        negative &= max(values) <= 1
        positive[profile] = min(values) >= 5
        if positive[profile]:
            means.extend(values)
            leave_out.extend(ranges)
            print("Leave-one-out low then high", *map(float, ranges))
    assert not negative and any(positive[a] and positive[b] for a, b in pairwise(RISING))
    assert [p for p in RISING if positive[p]] == ["rise6", "rise8"]
    assert min(leave_out) >= 5

    for speed, probe in COHORTS:
        def group(profile="rise6", channel="copy", mask="last2", branch=probe):
            return results[profile, speed, branch, channel, mask][0]

        print(speed, probe, "rise6 last 1/2/3, fall, hump, jump, mask tail",
              *(float(group(mask=f"last{k}")[5]) for k in (1, 2, 3)),
              *(float(group(p)[5]) for p in ("fall6", "hump", "jump")), counts["rise6", speed, probe, 2])
        print("N P D F C for copy, constant and late_only",
              [[float(n) for n in group(channel=c)[3:]] for c in CHANNELS])
        a, b = group(branch="A"), group(branch="B")
        assert a[0]-b[2] == (8 if speed == "low" else 9)
        assert a[1]-b[2] == a[0]-b[0] == 2
        assert group(channel="constant", mask="loss_one")[6] == 4
        assert group(channel="constant", mask="loss_all")[6] == 0

    copy, constant, late = [results["rise6", "low", "A", c, "last2"][0] for c in CHANNELS]
    assert copy[:3] == [33, 27, 27] and copy[:7] == late[:7]
    lost = sum(row[0][4] is None for row in results.values())
    max_abs = max(abs(r[0][4]) for key, r in results.items() if key[3] == "copy" and r[0][4] is not None)
    low, n = counts["rise6", "low", "A", 2]
    high, _ = counts["rise6", "high", "A", 2]
    result = json.loads((ROOT / "result.json").read_text(encoding="utf-8"))
    expected = [len(TOOLS)*2, len(results), 2*len(TOOLS), min(means)/1000, min(leave_out)/1000,
                max_abs/1000, n, low, high, constant[6]/1000, late[-1]/1000, lost]
    assert [Q(str(x["value"])) for x in result["metrics"]] == expected
    assert (result["outcome"], result["decision"]) == ("positive", "advance")
    art = ElementTree.parse(ROOT / "availability.svg")
    cells = {(int(t.get("x")), int(t.get("y"))): t.text for t in art.findall(".//{*}text")}
    for i, errors in enumerate(zip(*(losses("rise6", "low", "A", t) for t in TOOLS))):
        x = 283 + 90*i
        assert cells[x, 177] == str(i+1) and cells[x, 229] == str(mean(errors))
        assert cells[x, 291] == str(mean(errors)) if i < 6 else cells[x, 289] == "missing"
    print("Verified all 12 metrics, the illustrated visit errors and the positive synthetic rubric.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions for this audit.")
    verify_claims(*audit())
