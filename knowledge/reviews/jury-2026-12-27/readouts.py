"""Cross-check the released values using outputs from replay.py --run --checks --online."""
import csv
import json
import math
from pathlib import Path
import statistics as st
import sys

from replay import register


def read(root, file):
    return json.loads((root / file).read_text(encoding="utf8"))


def rows(root, file):
    with (root / file).open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def close(value, expected, digits):
    assert abs(value - expected) <= 0.5 * 10 ** -digits + 1e-12, (value, expected)


def simulation(root):
    a = read(root, "R15/summary.json")
    b = read(root, "independent/R15.json")
    assert a["outcome"] == b["own_outcome"] == "inconclusive"
    assert a["calls_vs_shape"] == b["own_calls"]
    assert a["validity"]["seeds"] == b["seeds"] == 5000
    assert a["validity"]["valid"] and a["validity"]["positive_control_pass"]
    assert len(a["validity"]["positive_control"]) == 8
    close(a["validity"]["energy_match_max_rel"] * 100, 0.97, 2)
    errors = []
    for config, table in a["contrasts"].items():
        for arm, v in table.items():
            for control in ("delta_vs_shape", "delta_vs_gauss"):
                if control not in v:
                    continue
                for metric, values in v[control].items():
                    for field in ("mean", "lo", "hi"):
                        own = b["tables"][config][arm][control][metric][field]
                        errors.append(abs(own - values[field]))
    assert len(errors) >= 180 and max(errors) < 1e-8
    print("R15 shared estimates / interval endpoints", len(errors), "max abs difference", max(errors))
    tab = a["contrasts"]["config_0"]
    for arm, printed in {
        "reader_8": [1.8, 1.3, 2.3], "deposit_-8": [3.8, 3.3, 4.4],
        "combined": [7.6, 6.7, 8.4], "reader_16": [4.0, 3.3, 4.7],
        "deposit_-16": [8.7, 7.9, 9.5],
    }.items():
        v = tab[arm]["delta_vs_shape"]["rank"]
        for field, expected in zip(("mean", "lo", "hi"), printed):
            close(v[field] * 100, expected, 1)
    for cfg, arm in [(0, "combined"), (0, "combined_opposed"), (1, "combined")]:
        v = a["contrasts"][f"config_{cfg}"][arm]["delta_vs_shape"]["rank"]
        print("rank pp", cfg, arm, [round(v[s] * 100, 4) for s in ("mean", "lo", "hi")])
    close(tab["combined"]["delta_vs_shape"]["transfer_um"]["mean"], -2.17, 2)
    close(tab["hetero_25"]["delta_vs_shape"]["decision_trunc"]["mean"] * 100, 5.3, 1)


def baselines(root):
    # R08 is a display-only historical run. R33 is averaged separately by parent.
    display = (root / "R08/out.txt").read_text()
    assert "147 | 0.04214 | 0.02492" in display and "49 | 0.03482 | 0.02615" in display
    for speed, target in [("130", [71.15, 147.49, 93.63]), ("300", [56.84, 58.90, 64.17])]:
        parents = read(root, "R33/out.txt")["R"][speed]["by_parent"]
        scores = [(v["median_mae_mm"], v["time_s"]["mae_mm"], v["distance_m"]["mae_mm"])
                  for v in parents.values()]
        assert len(scores) == 2 and all(x < min(y, z) for x, y, z in scores)
        for col, expected in zip(zip(*scores), target):
            close(st.mean(col) * 1000, expected, 2)
    print("IX matches both cohorts and both end-time holdouts")


def mechanics(root, archived):
    base = rows(archived, "modes.csv")
    for folder in [archived, root / "R01", root / "R01-np246", root / "R01-default"]:
        if not folder.is_dir():
            continue
        summary = read(folder, "summary.json")
        ratios = [r["ratio"] for r in summary["primary"]]
        assert len(ratios) == 8
        close(min(ratios), 0.0038, 4)
        close(max(ratios), 0.1055, 4)
        wider = [float(r["ratio"]) for r in rows(folder, "ratios.csv")
                 if r["variant"] == "span" and float(r["radial_depth_mm"]) == .5]
        close(max(wider), 0.297, 3)
        m = rows(folder, "modes.csv")
        assert len(m) == len(base) == 120 and sum(float(x["f1_hz"]) < 5000 for x in m) == 118
        def freq(table):
            return {(r["profile"], r["radial_depth_mm"], r["layer"], r["ktheta_Nm_per_rad"]):
                    float(r["f1_hz"]) for r in table}
        f, ref = freq(m), freq(base)
        assert f.keys() == ref.keys() and len(f) == 120
        shifts = {(profile, float(k)): f[profile, d, "4", k] - f[profile, d, "1", k]
                  for profile, d, layer, k in f if d == "0.5" and layer == "1"}
        prim = [v for (_, k), v in shifts.items() if k in (1e6, math.inf)]
        assert (round(min(prim)), round(max(prim)), round(min(shifts.values()))) == (183, 239, 89)
        print(folder.name, "max freq drift Hz", max(abs(f[k] - ref[k]) for k in f),
              "uniform", summary["checks"]["uniform_mode_fe_hz"], "min all / min primary / max",
              min(shifts.values()), min(prim), max(shifts.values()))
    hist = [r for r in rows(root, "R13/histories.csv")
            if (r["profile"], r["start_mm"], r["travel_m"], r["mode"], r["delta"])
            == ("flat", "0.05", "1000", "drift", "0.1")]
    assert len(hist) == 1
    close(float(hist[0]["lo_mm"]), .125831, 6)
    close(float(hist[0]["hi_mm"]), .15, 6)
    close(float(hist[0]["radius_um"]), 12.08, 2)
    for mechanism, expected in [("cooling", 48), ("settling", 40)]:
        data = [v for v in rows(root, "R25/campaign.csv") if v["case"] == mechanism]
        seeds = {r["seed"] for r in data}
        assert len(data) == 96 and len(seeds) == 48
        assert sum(all(int(r["signature"]) for r in data if r["seed"] == s) for s in seeds) == expected
    r = [v for v in rows(root, "R03/bounds.csv") if v["case"] in ("plus", "minus")
         and v["Vc_A"] != "180" and float(v["delay_tolerance"]) == 0.0001]
    for power, target in [(.01, 0), (.02, 3), (.05, 20)]:
        subset = [x for x in r if float(x["force_tolerance"]) == power]
        assert len(subset) == 20
        n = sum(float(t["inner_lo"]) * float(t["inner_hi"]) < 0 for t in subset)
        assert n == target, (power, n)
    print("Load, cooling and force bounds checked")


def prediction(root):
    grid = rows(root, "R24/grid.csv")
    fits = rows(root, "R24/fits.csv")
    for speed, gains, percent in [("120", [4.490, .879, .226], 26.8),
                                  ("270", [2.347, -.116, .054], 27.1)]:
        group = [r for r in fits if r["case"] == "linear" and r["speed"] == speed]
        assert len(group) == 192
        def error(model):
            return st.mean(abs(float(r[model + "_interaction"]) - 8) for r in group)
        close((1 - error("paired") / error("unpaired")) * 100, percent, 1)
        for model, target in zip(["exposure", "unpaired", "rotated"], gains):
            selected = [r for r in grid if (r["case"], r["speed"], r["group"], r["model"])
                        == ("linear", speed, "all", model)]
            assert len(selected) == 1
            close(float(selected[0]["gain_mm"]) * 1000, target, 3)
            if model != "exposure":
                assert float(selected[0]["high_mm"]) * 1000 < 2
    pooled, = rows(root, "R14/pooled.csv")
    close(float(pooled["visit_pct"]), 89.60, 2)
    close(float(pooled["insert_pct"]), 70.64, 2)
    loss = [float(r["loss_pp"]) for r in rows(root, "R14/coverage.csv")
            if r["inserts"] in ("9", "19", "39") and abs(int(r["terminal_shift_um"])) == 10]
    assert len(loss) == 6
    close(min(loss), 19.82, 2)
    close(max(loss), 19.98, 2)
    res = read(root, "R35/summary.json")
    assert res["pairs"] == 12 and res["witness"]["min_paired_delay"] == 1
    close(res["witness"]["min_total_gain_nm"] / 9 / 1000, 5.333, 3)
    print("X, coverage and warning example checked")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    dest = Path(sys.argv[1])
    simulation(dest)
    baselines(dest)
    mechanics(dest, Path(register()["R01"]))
    prediction(dest)
    close(1.96 * 15 * math.sqrt(1.6 / 99), 3.74, 2)
    assert 214 - 2 * 201 + 199 == 11 and 99 * 3 * 3 == 891
    print("Appendix arithmetic checked. These are planning assumptions.")
