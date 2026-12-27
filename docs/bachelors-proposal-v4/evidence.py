"""Check the proposal against archived results and redraw the two-panel vector figure."""
from pathlib import Path
import json
import math
import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
V3 = HERE.parents[1] / "v3"


def load(rel):
    return json.loads((V3 / rel).read_text(encoding="utf8"))


def check():
    d = load("experiments/e04_registration/results/diagnosis.json")
    pairs = [r["from_0_ff"] for r in d["wear_decay_and_drift"].values()]
    counts = [(sum(x["supported"] for x in p), len(p)) for p in pairs]
    assert list(d["wear_decay_and_drift"]) == ["CT017_1", "CT018_1", "CT019_1"]
    assert counts == [(1, 14), (6, 15), (0, 20)]
    mask = load("experiments/e05_e07_vision/results/e06_segmentation.json")["metric_mismatch_demo"]
    notch = next(x for x in mask["scenarios"] if x["scenario"] == "missed_narrow_notch_85um")
    assert (round(notch["iou"], 3), round(notch["vb_mean_err_um"], 2), notch["vb_max_err_um"]) == (.979, -3.19, -85)
    e = load("experiments/e08_e09_e14_sim/results/e09_morphology_sensitivity.json")
    cases = e["equal_area_experiment"]
    assert cases["target_area_um2"] == 24000 and cases["w_true_um"] == 250
    assert cases["max_area_rel_err"] <= .0025
    values = [cases["cases"][i]["delta_w_geom_st11_um"] for i in (0, 5, 4, 3, 2)]
    assert values == [0, -21.818, 10.909, 25.455, 32.727]
    r = e["signed_cancellation"]
    assert (r["n_corners"], r["mean_delta_w_obs_um"], r["mae_delta_w_obs_um"],
            r["frac_abs_gt_15um"]) == (3000, -.098, 22.707, .781)
    s = load("stats/results/e02_sample_size.json")
    pilot, _, main, *_ = s["provisional_design_table"]
    assert (pilot["hw95_insert_t_um"], main["hw95_insert_t_um"]) == (19.90, 6.83)
    assert (pilot["assumed_sd_dep_clr_um"], pilot["assumed_icc"]) == ("15 / 10", .3)
    w = s["equal_n_workload_decomposition"]
    equal = w["at_equal_n_111_111"]
    a, b, c = [x["point_clicks"] for x in (w["v2_old_111_111_k3_twice"], equal["mark_once_only"], equal["mark_once_plus_k2"])]
    assert (a, b, c) == (87912, 51282, 36630)
    assert [round(x, 2) for x in (a/b, b/c, a/c)] == [1.71, 1.40, 2.40]
    p = next(x for x in s["predictive_model_riley_2020"] if
             (x["p_params"], x["prevalence"], x["c_stat"]) == (3, .35, .8))
    assert (p["n_crit1_shrinkage"], p["n_crit2_optimism"], p["n_crit3_intercept"]) == (95, 71, 350)
    assert math.ceil(1.96**2 * .35 * .65 / .05**2) == 350
    assert p["deff"] * 95 == 152 and p["n_required_clustered"] == 560
    g = next((V3 / "uncertainty/results").glob("e03_*.json"))
    scenarios = json.loads(g.read_text(encoding="utf8"))["scenarios"]
    assert [round(scenarios[f"V3 Tgt k={k} (gate 5 rect)"]["U_k2_diff_um"], 2) for k in (3, 2)] == [11.94, 13.26]
    m = load("experiments/e13_cleaning_rule/results/e13_cleaning_rule.json")
    assert not m["industrially_validated"]
    h = m["model_benchmark"]["calibrated_hgb"]
    for cohort, n, auc, sens in [("in_domain_true", 1200, .9629, .8205), ("shifted_true", 600, .9246, .4779)]:
        x = h[cohort]
        assert (x["n"], x["threshold"], x["roc_auc"], x["sensitivity"]) == (n, .5, auc, sens)
    print("E02, E03, E04, E06, E09, E13 and independent arithmetic checks passed.")
    return pairs, counts, values


def draw(pairs, counts, values):
    ink, teal, ochre = "#142F47", "#006861", "#A24918"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5,
                         "text.color": ink, "axes.labelcolor": ink,
                         "xtick.color": ink, "ytick.color": ink, "pdf.fonttype": 42})
    fig = plt.figure(figsize=(6.90, 2.04))
    left, right = fig.add_axes([.095, .247, .323, .556]), fig.add_axes([.674, .247, .30, .556])
    fig.text(.008, .91, "A   Matching a later image to the first", weight="bold", fontsize=9.2)
    fig.text(.508, .91, "B   Equal-area deposits in simulation", weight="bold", fontsize=9.2)
    for i, (rows, (good, total)) in enumerate(zip(pairs, counts)):
        left.scatter([r["dt_s"] for r in rows], [2-i]*total, marker="s", s=23,
                     c=[teal if r["supported"] else "#D1DAE1" for r in rows])
        left.text(627, 2-i, f"{good}/{total}", va="center", fontsize=8.5, weight="bold")
    left.set(xlim=(10, 620), ylim=(-.45, 2.45), xticks=[30, 150, 300, 450, 600],
             yticks=[2, 1, 0], yticklabels=["CT017", "CT018", "CT019"], xlabel="Elapsed cutting time (s)")
    right.axvline(0, color="#647483", lw=.8)
    right.barh(range(5), values, height=.46, color=[ochre if v < 0 else teal for v in values])
    for i,v in enumerate(values):
        right.text(v+(-1.2 if v < 0 else 1.2), i, f"{v:+.1f}" if v else "0",
                   va="center", ha="right" if v < 0 else "left", fontsize=8)
    right.set(yticks=range(5), yticklabels=["Interior", "Masking", "Straddling", "Wide, thin", "Tall, narrow"],
              xlim=(-39, 49), xticks=[-30,-15,0,15,30,45], ylim=(4.55, -.55),
              xlabel="Apparent width error (µm)")
    for ax in (left, right):
        ax.tick_params(axis="both", length=0, pad=3)
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#E0E6E9", lw=.55)
        for spine in ax.spines.values():
            spine.set_visible(False)
    fig.savefig(HERE / "figures/evidence.pdf", metadata={"CreationDate": None, "ModDate": None})


if __name__ == "__main__":
    draw(*check())
