"""Independent q-0007 audit. Run from the root with Python 3.12 and the public workbook path."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product, pairwise
import json
from math import ceil, exp, fsum, log, sqrt
from pathlib import Path
from statistics import mean
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
G = (0, -.5, -.25, .25, .5, .75, 1)
LENGTHS = (.5, 1, 1.5, 2, 2.5)
LIMITS = (2, 5, 10, 20)
EDGES = ("CT011_4", "CT012_1", "CT014_4", "CT015_1")
MODELS = ("hold", "add", "shared", "free", "kernel", "hybrid")


class Audit:
    """Strip a checked full key from the index, flag duplicates and omitted rows."""
    def __init__(self, name, types, count):
        self.name, self.err = name, 0.
        with (HERE / (name + ".csv")).open(encoding="utf-8", newline="") as stream:
            reader = csv.reader(stream)
            self.width = len(next(reader))
            self.data = {}
            for row in reader:
                assert len(row) == self.width
                key = tuple(t(x) for t, x in zip(types, row))
                assert key not in self.data, key
                self.data[key] = tuple(map(float, row[len(key):]))
            assert len(self.data) == count

    def expect(self, key, *values):
        for found, target in zip(self.data.pop(key), values, strict=True):
            error = abs(found - target)
            assert error <= (0 if isinstance(target, int) else 1e-8), (key, found, target)
            self.err = max(self.err, error)

    def finish(self):
        assert not self.data
        print(self.name, "max absolute error", self.err)


def evolve(w, km, model):
    """Integrate the rate in metres with fourth-order Runge-Kutta."""
    shape, rate = model
    n = max(32, ceil(120 * km))
    dx = km * 1000 / n

    def inc(v):
        return dx * rate / 1000 * (1 + shape * (v / .15 - 1))

    for _ in range(n):
        a = inc(w)
        b = inc(w + a/2)
        c = inc(w + b/2)
        d = inc(w + c)
        w += (a + 2*b + 2*c + d) / 6
    return w


def compare(w, x, y, lo, hi):
    left = evolve(evolve(w, x, lo), y, hi)
    right = evolve(evolve(w, y, hi), x, lo)
    # Independent cancellation test, also guard against sign mistakes.
    gap = left - right
    if not (x * y * lo[1] * hi[1]) or lo[0] == hi[0]:
        assert abs(gap) < 1e-12
        gap = 0.
    else:
        assert gap * (hi[0] - lo[0]) > 0
    return left, right, gap


def analytical():
    audit = Audit("screen", (float,)*6, 1764)
    tally = {x: Counter() for x in LENGTHS}
    qualify = defaultdict(set)
    signs, examples = Counter(), {}
    largest = 0.
    lengths = [(x, x) for x in LENGTHS] + [(1, 0), (0, 1), (1, 2), (2, 1)]
    for (x, y), g, h, w, rh in product(lengths, G, G, (.10, .15), (.012, .01825)):
        l, r, delta = compare(w, x, y, (g, .012), (h, rh))
        assert w <= min(l, r) <= max(l, r) <= .30
        hits = [abs(delta) > limit/1000 + 1e-9 for limit in LIMITS]
        times, volumes = [], []
        for order in (((x, 300), (y, 400)), ((y, 400), (x, 300))):
            times.append(sum(dist*1000/speed for dist, speed in order))
            volumes.append(sum(dist*1e6*.1*1/1000 for dist, speed in order))
        assert times[0] == times[1] and volumes[0] == volumes[1]
        audit.expect((w, x, y, g, h, rh), times[0], volumes[0], l, r, delta, 1, *hits)
        if x == y and rh != .012:
            tally[x].update({m: int(v) for m, v in zip(LIMITS, hits)})
            largest = max(largest, abs(delta))
            if hits[1]:
                qualify[g, h, delta > 0].add((w, x))
                signs[delta > 0] += 1
            if g == -.5 and h == 1:
                examples[x] = delta*1000
    qualified = sum(any(set(product((.10, .15), pair)) <= hits for pair in pairwise(LENGTHS))
                    for hits in qualify.values())
    audit.finish()
    print("counts in band order", [list(tally[x].values()) for x in LENGTHS])
    print("sign counts", signs, "qualifiers", qualified, "example in um", examples)
    return [1764, 490, signs.total(), qualified, largest]


def load(path):
    assert sha256(path.read_bytes()).hexdigest() == "6c44272f394817e4ded071127828b020cb9dbff54a6628c3801c1f60ae9feebb"
    with ZipFile(path) as z:
        root = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    ids, data = set(), defaultdict(list)
    for row in root.iterfind(".//{*}row"):
        cells = {c.get("r").rstrip("0123456789"): "".join(c.itertext()).strip()
                 for c in row.iterfind("{*}c")}
        code = cells.get("A", "")
        if not code.startswith("ES") or "_" not in code:
            continue
        assert code not in ids
        ids.add(code)
        edge = cells.get("N")
        if edge not in EDGES:
            continue
        assert cells["M"] == edge.split("_")[0]
        assert [cells[k] for k in "GFLK"] == ["C45", "SE004", "C2839", "CNMG160608-MM5"]
        assert [float(cells[k]) for k in "UST"] == [.25, 1.6, 130 if edge in EDGES[:2] else 300]
        start, end, width = [float(cells[k]) for k in ("Q", "R", "AG")]
        assert end - start == 30 and 0 < width < 350
        data[edge].append((start, width / 1000))
    assert len(ids) == 687 and len({s.split("_")[0] for s in data}) == 4
    for name, n in zip(EDGES, (21, 36, 6, 7)):
        group = sorted(data[name])
        assert [t for t, _ in group] == [30*i for i in range(n)]
        data[name] = [w for _, w in group]
    return data

def estimate(y, step, shape):
    def transform(v):
        return (.15 / shape) * log(1 + shape * (v - .15)/.15) if shape else v
    u = [transform(v) for v in y]
    r = max(0., fsum(i*(v-u[0]) for i, v in enumerate(u)) /
            (step * sum(i*i for i in range(len(y)))))
    law = (shape, r)
    squared = [(evolve(y[0], step*i, law) - y[i])**2 for i in range(1, len(y))]
    return law, sqrt(mean(squared))


def ridge(x, y, query):
    def k(a, b):
        return exp(-2*(a-b)**2)-exp(-2*a*a)-exp(-2*b*b)+1

    # Cholesky factor, then two triangular substitutions.
    n = len(y)
    a = [[0.]*n for _ in y]
    for i in range(n):
        for j in range(i+1):
            residual = k(x[i], x[j]) - fsum(a[i][m]*a[j][m] for m in range(j))
            a[i][j] = sqrt(residual + .1) if i == j else residual / a[j][j]
    w = list(y)
    for i in range(n):
        w[i] = (w[i] - fsum(w[j]*a[i][j] for j in range(i))) / a[i][i]
    for i in reversed(range(n)):
        w[i] = (w[i] - fsum(w[j]*a[j][i] for j in range(i+1, n))) / a[i][i]
    return [fsum(k(t, v)*c for v, c in zip(x, w)) for t in query]


def transfer(data):
    fits = Audit("fits", (str, str, float), 56)
    held = Audit("held", (str, str, str, int, str), 48)
    orders = Audit("reversals", (str, float, float, float), 588)
    mae, last = defaultdict(list), defaultdict(list)
    beyond, decreases, violations = {}, Counter(), Counter()
    near_count, envelopes = Counter(), defaultdict(list)
    equal = 0
    speeds = (130, 300)
    for i, j in product((0, 1), repeat=2):
        train, test = [EDGES[i], EDGES[j+2]], [EDGES[1-i], EDGES[3-j]]
        fold = f"{i}-{j}"
        assert set(train).isdisjoint(test)
        by_speed = [{g: estimate(data[tool], rate/2000, g) for g in G}
                    for tool, rate in zip(train, speeds)]
        chosen = [min(G, key=lambda g: laws[g][1]) for laws in by_speed]
        shared = min(G, key=lambda g: fsum(laws[g][1]**2 for laws in by_speed))
        for k, table in enumerate(by_speed):
            src, dst = train[k], test[k]
            y, z = data[src], data[dst]
            x = [speeds[k]*t / 2000 for t in range(1, len(y))]
            u = [speeds[k]*t / 2000 for t in range(1, len(z))]
            beyond[dst] = sum(t > max(x) for t in u)
            for g, ((_, r), error) in table.items():
                fits.expect((fold, src, g), r, error, shared == g, chosen[k] == g)
            for method in MODELS:
                g = {"add": 0, "shared": shared, "free": chosen[k], "hybrid": chosen[k]}.get(method)
                law = table[g][0] if g is not None else (0, 0)
                pred = [evolve(z[0], t, law) for t in u]
                if method in ("kernel", "hybrid"):
                    errors = [v - evolve(y[0], t, law) for t, v in zip(x, y[1:])]
                    pred = [v + e for v, e in zip(pred, ridge(x, errors, u))]
                steps = sum(b < a-1e-12 for a, b in pairwise([z[0]] + pred))
                invalid = sum(not (0 < v <= .35) for v in pred)
                err = mean(abs(a-b) for a, b in zip(z[1:], pred))
                final = pred[-1] - z[-1]
                held.expect((fold, src, dst, speeds[k], method), len(u), beyond[dst], err, final, steps, invalid)
                decreases[method] += steps
                violations[method] += invalid
                mae[method, dst].append(err)
                last[method, dst].append(final)
        lo = max(min(data[name]) for name in train)
        hi = min(max(data[name]) for name in train)
        for g, h in product(G, repeat=2):
            low, high = by_speed[0][g], by_speed[1][h]
            near = all(laws[v][1] - laws[best][1] <= .005 + 1e-12
                       for laws, v, best in zip(by_speed, (g, h), chosen))
            for meters in (10, 50, 100):
                s = meters/1000
                l, r, gap = compare(lo, s, s, low[0], high[0])
                support = hi > lo and lo <= min(l, r) <= max(l, r) <= hi
                orders.expect((fold, s, g, h), chosen == [g, h], near, lo, hi, l, r, gap, support)
                if near:
                    near_count[fold, meters] += 1
                    if support:
                        envelopes[fold, meters].append(gap*1000)
                        equal += int(g == h)
    for table in (fits, held, orders):
        table.finish()
    print("beyond training", beyond, "down", decreases, "outside", violations)
    print("hybrid signed last um", [round(1000*mean(last['hybrid', e]), 2) for e in EDGES])
    speed_scores = {}
    fig = ET.parse(HERE / "transfer.svg")
    labels = [node.text for node in fig.iterfind(".//{*}text") if node.get("font-size") == "17"
              and float(node.get("y")) < 440]
    widths = [float(node.get("width")) for node in fig.iterfind(".//{*}rect") if node.get("height") == "21"]
    for method in MODELS:
        assert all(len(mae[method, e]) == 2 for e in EDGES)
        row = [mean(mae[method, e]) for e in EDGES]
        pair = [mean(row[:2]), mean(row[2:])]
        for speed, score in zip(speeds, pair):
            speed_scores[method, speed] = score
            label = f"{1000*score:.2f}"
            assert labels.pop(0) == label and abs(widths.pop(0) - 3.9*float(label)) < 1e-8
        print(method, [round(v*1000, 2) for v in row + pair])
    assert not labels and not widths
    accepted = [method for method in MODELS if decreases[method] == violations[method] == 0
                and all(mean(mae["hold", e]) - mean(mae[method, e]) >= .005 for e in EDGES)]
    print("forecast gate", accepted)
    print("shape transfer gate", all(mean(mae[m, e]) - mean(mae['free', e]) >= .005
                                    for m, e in product(("add", "shared"), EDGES)))
    for key in sorted(near_count):
        v = envelopes[key]
        print(key, len(v), near_count[key], (round(min(v), 3), round(max(v), 3)) if v else None)
        if v:
            assert -1 < min(v) < 0 < max(v) < 1
    return [len(data), sum(len(t)-1 for t in data.values()),
            *(speed_scores[model, speed] for speed, model in product(speeds, ("add", "hybrid"))),
            decreases['kernel'], decreases['hybrid'], near_count.total(),
            sum(map(len, envelopes.values())), equal]


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/public/extradrey-v1/workbook.xlsx")
    expected = analytical() + transfer(load(path))
    metrics = json.loads((HERE / "result.json").read_text(encoding="utf-8"))["metrics"]
    for target, entry in zip(expected, metrics, strict=True):
        assert abs(entry["value"] - target) <= (0 if isinstance(target, int) else 1e-8), (entry, target)
    print("Result metrics verified", expected)
