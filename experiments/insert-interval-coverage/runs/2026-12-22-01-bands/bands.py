"""Coverage of an entire synthetic turning insert with a fixed predictor."""
import csv
import math
import random
import sys
from pathlib import Path

SEED = 2026122209
REPEATS = 65536
VISITS = 8
SIZES = (6, 8, 9, 18, 19, 39)
DRIFTS = (0, -5, 5, -10, 10, -20, 20)  # terminal shift in micrometres
# 4 finite sizes x (7 probabilities, 6 paired differences, 1 mean width)
# plus 3 means for the deliberately pooled comparator.
EPS = math.sqrt(math.log(2 * 59 / 0.01) / (2 * REPEATS))


def rank(n):
    return (9 * (n + 1) + 9) // 10


def save(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def errors(draw):
    offset = 30 * draw() - 15
    return [offset + (12 * draw() - 6) for _ in range(VISITS)]


def main(folder):
    draw = random.Random(SEED).random
    finite = [n for n in SIZES if rank(n) <= n]
    assert finite == [9, 18, 19, 39] and rank(48) == 45
    # Minimum adjacent width increment and admissible range, in micrometres.
    assert 25 - 20 / VISITS - 12 > 0 and 65 - 21 - 20 > 0 and 240 + 21 + 20 < 300
    lost = {(n, d): 0 for n in finite for d in DRIFTS}
    rescued = lost.copy()
    matches = dict.fromkeys(finite, 0)
    widths = dict.fromkeys(finite, 0.0)
    pool_width = 0.0
    pooled_visits = pooled_paths = 0
    for _ in range(REPEATS):
        draws = [errors(draw) for _ in range(39)]
        test = errors(draw)
        scores = [max(map(abs, row)) for row in draws]
        probe = {d: max(abs(e + d * j / VISITS) for j, e in enumerate(test, 1)) for d in DRIFTS}

        pooled = sorted(abs(e) for row in draws[:6] for e in row)[rank(48) - 1]
        pool_width += 2 * pooled
        pooled_visits += sum(abs(e) <= pooled for e in test)
        pooled_paths += probe[0] <= pooled

        for n in finite:
            q = sorted(scores[:n])[rank(n) - 1]
            assert 0 < q <= 21 and q != probe[0]
            widths[n] += 2 * q
            hit = probe[0] <= q
            matches[n] += hit
            for d, score in probe.items():
                lost[n, d] += hit and score > q
                rescued[n, d] += not hit and score <= q

    rows = []
    decisions = []
    for n in SIZES:
        k = rank(n)
        # Exhaust every possible test rank among n+1 distinct exchangeable scores.
        order = list(range(1, n + 2))
        hits = 0
        for test in order:
            other = [r for r in order if r != test]
            hits += k > n or test <= other[k - 1]
        assert hits == k
        exact = hits / (n + 1)
        if k <= n:
            assert abs(matches[n] / REPEATS - exact) <= EPS
        for d in DRIFTS:
            unbounded = k > n
            a, b = lost.get((n, d), 0), rescued.get((n, d), 0)
            base = REPEATS if unbounded else matches[n]
            shifted = base - a + b
            assert a <= base and b <= REPEATS - base and (d or not (a or b))
            loss = 100 * (a - b) / REPEATS
            margin = 0 if unbounded or not d else 200 * EPS
            if d and not unbounded:
                decisions.append((n, d, loss - margin, loss + margin))
            rows.append(dict(
                inserts=n, rank=k, terminal_shift_um=d, matched_exact_pct=100 * exact,
                unbounded_fraction=int(unbounded), matched_hits=base, lost=a, rescued=b,
                shifted_hits=shifted, coverage_pct=100 * shifted / REPEATS,
                coverage_margin_pp=0 if unbounded else 100 * EPS, loss_pp=loss,
                loss_low_pp=loss - margin, loss_high_pp=loss + margin,
                mean_width_mm="inf" if unbounded else widths[n] / REPEATS / 1000,
                width_margin_mm="" if unbounded else 0.042 * EPS))
    assert len(rows) == 42 and len(decisions) == 24
    save(folder / "coverage.csv", rows)
    save(folder / "pooled.csv", [dict(
        inserts=6, visits_per_insert=VISITS, rank=rank(48),
        visit_hits=pooled_visits, insert_hits=pooled_paths,
        visit_pct=100 * pooled_visits / (VISITS * REPEATS),
        insert_pct=100 * pooled_paths / REPEATS, margin_pp=100 * EPS,
        mean_width_mm=pool_width / REPEATS / 1000, width_margin_mm=0.042 * EPS)])
    primary = [lo for n, d, lo, _ in decisions if n != 18 and abs(d) == 10]
    assert len(primary) == 6
    result = "positive" if min(primary) > 5 else (
        "negative" if max(hi for _, _, _, hi in decisions) < 2 else "inconclusive")
    print(result, "minimum primary lower bound (pp)", min(primary))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
