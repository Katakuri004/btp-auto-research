"""Check and draw the photograph and network results quoted in Version 8. No laboratory data.

python photos.py            check the numbers quoted in Chapters 6 to 8 (standard library only)
python photos.py --plot     redraw controls.pdf and whole.pdf (Matplotlib)
python photos.py --extract  rebuild network.json from the project run folder
python photos.py --pair     redraw pair.jpg from the local public photographs
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figures"
RUN = HERE.parents[2] / "experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits" if len(HERE.parents) > 2 else HERE
EDGES = "CT011_1", "CT012_4", "CT013_2"
DARK, MID, LIGHT = "#182c3c", "#3d6974", "#8d989b"


def extract():
    cv, lock, extra, lab = (json.loads((RUN / f).read_text(encoding="utf-8")) for f in ("cv.json", "locked.json", "extra.json", "label-check.json"))
    keys = ["hidden_mae_mid", "hidden_mae_photo_linear", "hidden_mae_linear", "gain_over_photo_linear", "visible_mae", "coverage90",
            "mean_width_abs_error", "cannot_tell_rate", "mae_answered", "mae_cannot_tell"]
    pick = lambda d: {k: round(d[k], 3) for k in keys}
    d = {"source": "experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits", "photos": cv["photos"], "cases": cv["pasted_cases"],
         "photos_per_insert": {**cv["photos_per_insert"], **lock["photos_per_insert"]},
         "summary": {k: {"mean": round(cv["summary"][k]["mean"], 3), "ci95": [round(x, 3) for x in cv["summary"][k]["ci95"]]} for k in keys},
         "per_insert": {p: pick(q) for p, q in cv["per_insert"].items()}, "withheld": {p: pick(q) for p, q in lock["per_insert"].items()},
         "t_interval_gain": [round(x, 5) for x in extra["t_interval_95"]["gain_over_photo_linear"]], "by_gap_width": extra["hidden_error_um_by_gap_width"],
         "mean_width_error": extra["mean_width_abs_error_um"], "parameters_million": extra["parameters_million"],
         "outline_150x_vs_100x_um": {p: round(q["mae"], 2) for p, q in lab["human_label_150x_vs_100x_mae_um"].items()}}
    (HERE / "network.json").write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")


def check():
    n, a = (json.loads((HERE / f).read_text(encoding="utf-8")) for f in ("network.json", "natural.json"))
    s, r1 = n["summary"], lambda x: round(x, 1)
    assert (n["photos"], n["cases"]) == (128, 1024)
    assert [r1(s[k]["mean"]) for k in ("hidden_mae_mid", "hidden_mae_photo_linear", "hidden_mae_linear", "visible_mae", "mean_width_abs_error")] == [20.1, 19.8, 15.0, 15.1, 8.8]
    assert [round(x, 2) for x in n["t_interval_gain"]] == [-.27, -1.02, .47]
    assert round(100 * s["coverage90"]["mean"]) == 87 and [round(s[k]["mean"]) for k in ("mae_cannot_tell", "mae_answered")] == [34, 19]
    assert [r1(n["withheld"][p][k]) for p in ("CT011", "CT012") for k in ("hidden_mae_mid", "hidden_mae_photo_linear")] == [16.4, 17.1, 11.8, 11.4]
    o = n["outline_150x_vs_100x_um"].values()
    assert (r1(min(o)), r1(max(o)), round(sum(o) / len(o))) == (5.5, 15.9, 10)
    assert [r1(q[k]) for q in n["by_gap_width"].values() for k in ("network", "photo_only_line", "line_with_true_ends")] == [18.7, 18.8, 13.0, 19.3, 19.1, 13.9, 18.3, 18.2, 13.9, 23.4, 22.5, 18.6]
    assert [r1(x) for k in ("hidden_mae_mid", "hidden_mae_photo_linear") for x in s[k]["ci95"]] == [16.4, 23.4, 16.2, 23.2]
    assert {q["next"]["dt_s"] for q in a["candidates"] if q["next"] and q["next"]["readable_um"] >= 100} == {30.0}
    assert [a[k] for k in ("photographs_with_marked_adhesion", "marked_um", "on_border_um")] == [35, 11624, 490]
    assert a["candidates_100um"] == {"CT011": 3, "CT012": 18, "CT013": 1} and a["candidate_edges"] == ["CT011_1", "CT012_4", "CT013_2"]
    c = a["contrast"]
    assert c["photographs"] == 22 and [c[k]["mean_um"] for k in ("upper", "lower", "width", "picture")] == [14.4, -2.9, -17.3, 16.1]
    assert (c["width"]["sd_um"], c["width"]["min_um"], c["width"]["max_um"]) == (8.2, -35.9, -6.6)
    assert c["width"]["by_insert_um"] == {"CT011": -20.5, "CT012": -16.4, "CT013": -24.3}
    assert all(q["width_marked"] < q["width_clear"] and q["picture_marked"] > q["picture_clear"] for q in c["rows"])
    e = a["earlier"]
    assert (e["cases"], e["mean_gain_um"], e["inserts_improved"]) == (726, .66, 4)
    assert [r1(x) for x in a["reference"]["mean"].values()] == [16.8, 11.2, 11.6]
    d, g = (json.loads((HERE / f).read_text(encoding="utf-8")) for f in ("readings.json", "design.json"))
    show = lambda q: (q["n"], q["on_mean"]["mean"], q["on_max"]["mean"], q["on_max"]["over_15"])
    w, p, v = d["whole"], d["pairs"], d["published"]
    assert show(w["all"]) == (34, 2.8, 8.5, 10) and [show(w["by_edge"][e]) for e in EDGES] == [(8, 1.8, 5.0, 1), (22, 3.0, 8.8, 7), (4, 3.3, 13.5, 2)]
    t = w["all"]
    assert (t["land_mean"], t["largest_mean"], t["marked_median"], t["stands_out"], t["widest_on_metal"]) == (69.7, 119.7, .15, 15.8, 21)
    assert t["on_mean"]["over_15"] == 0 and (round(t["on_mean"]["max"]), t["on_max"]["max"]) == (12, 34.0)
    assert (round(100 * 2.8 / 66.9), round(100 * 8.5 / 111.2)) == (4, 8) and [round(w["by_edge"][e]["land_mean"]) for e in EDGES] == [58, 71, 83]
    assert show(w["curved_edge_line"]) == (34, 2.8, 8.1, 9) and show(d["whole_100x"]["all"]) == (34, 3.0, 8.7, 9)
    h = d["sham"]
    assert (h["photographs"], show(h), h["on_max"]["min"], h["on_max"]["max"]) == (18, (204, 0, -1.1, 2), -48.4, 22.0)
    cell = lambda k, x: (p[k][x]["mean"], p[k][x]["sd"])
    assert [cell("goes", x) for x in ("upper", "lower", "width")] == [(14.2, 8.5), (-2.8, 6.2), (-17.0, 8.2)]
    assert [cell("stays", x) for x in ("upper", "lower", "width")] == [(-2.4, 10.5), (-.6, 4.2), (1.8, 8.0)]
    assert [cell("comes", x) for x in ("upper", "lower", "width")] == [(-14.3, 7.9), (2.6, 7.8), (16.9, 13.1)]
    assert [(p[k]["width"]["n"], sum(q[2] < 0 for q in p[k]["values"])) for k in ("goes", "stays", "comes")] == [(22, 22), (7, 3), (23, 2)]
    b = p["placebo"]
    assert (p["comes_sharing_a_photograph_with_goes"], sum(q["metal_in_second_um"] > 0 for q in d["chosen"]), len(d["chosen"])) == (20, 5, 12)
    assert [show(d["whole_100x"]["by_edge"][e]) for e in EDGES] == [(9, 2.0, 10.7, 3), (22, 3.4, 7.7, 5), (3, 2.7, 10.0, 1)]
    assert (b["pairs"], b["repeats"], b["mean"], b["low"], b["high"], b["lowest"], b["as_low"]) == (21, 2000, -.6, -4.0, 2.5, -6.9, 0)
    z = p["clear_stretch"]
    assert (z["falls"], round(z["largest_fall"]), round(p["edges_equal_weight"]), round(p["without_that_pair"])) == (10, -29, -20, -17)
    assert [v[k] for k in ("values", "steps", "edges", "falls", "mask_steps", "mask_falls", "mask_falls_over_10")] == [627, 569, 58, 0, 60, 27, 13]
    assert (v["with_metal"]["CT011_1"]["over"], v["without_metal"]["CT011_1"]["over"]) == (46.0, 3.8)
    r = d["repeat"]["three_edges"]
    assert (r["visits"], r["one_position"], r["mean_width"], r["largest_width"]) == (52, 9.1, 3.9, 12.8)
    assert round(v["growth_um_per_s"]["CT012_4"], 2) == .15
    assert (g["signed"]["8"]["5"], g["signed"]["10"]["5"], g["signed"]["8"]["10"], g["signed"]["10"]["10"]) == (.33, .42, .87, .94)
    assert g["shift_found_8_times_in_10"] == {"8": 9.1, "10": 7.9} and g["false_effect_if_twice_as_noisy"] == {"signed": .02, "size": .28}
    assert g["clear_control_passes"] == {"8": .4, "10": .56} and g["nine_readings_within_15um"]["both_states"] == .39
    assert g["signed"]["10"]["3"] == .18 and list(g["both_groups_complete"].values()) == [.12, .37, .46]
    print("Photograph, network and design numbers agree with the saved records.")
    return n, a


def draw(n, a):
    import matplotlib
    matplotlib.use("pdf")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 10, "axes.spines.right": False, "axes.spines.top": False, "axes.linewidth": .8, "legend.frameon": False,
                         "pdf.fonttype": 42, "font.family": "DejaVu Sans", "axes.axisbelow": True})

    def finish(fig, name):
        fig.savefig(OUT / (name + ".pdf"), bbox_inches="tight", pad_inches=.055, metadata={"CreationDate": None, "ModDate": None})
        plt.close(fig)

    d = json.loads((HERE / "readings.json").read_text(encoding="utf-8"))
    import random
    random.seed(1)
    MARK = {"CT011_1": "s", "CT012_4": "o", "CT013_2": "^"}
    fig, ax = plt.subplots(figsize=(5.7, 2.95))
    P = d["pairs"]
    ax.axvspan(P["placebo"]["low"], P["placebo"]["high"], color="#dfe5e7", lw=0, zorder=0)
    for y, (k, t) in enumerate((("goes", "Metal goes"), ("stays", "Metal stays"), ("comes", "Metal appears"))):
        for e, _, v in P[k]["values"]:
            ax.scatter(v, -y + random.uniform(-.2, .2), s=24, marker=MARK[e], facecolors="white" if e != "CT012_4" else MID, edgecolors=DARK, lw=.8, zorder=3,
                       label=e if y == 0 and e not in ax.get_legend_handles_labels()[1] else None)
        ax.plot([P[k]["width"]["mean"]] * 2, [-y - .33, -y + .33], color="#b4511f", lw=2.2, zorder=4)
    ax.axvline(0, color=LIGHT, lw=.8)
    ax.set(yticks=[0, -1, -2], yticklabels=[f"{t}\n{P[k]['width']['n']} pairs" for k, t in (("goes", "Metal goes"), ("stays", "Metal stays"), ("comes", "Metal appears"))], xlim=(-42, 62), ylim=(-2.5, .5), xlabel="Change in width, marked less clear stretches (µm)")
    ax.tick_params(axis="y", length=0)
    ax.legend(ncol=3, loc="lower left", bbox_to_anchor=(-.02, 1), columnspacing=1, handletextpad=.2, fontsize=9.3)
    finish(fig, "controls")

    rows = d["whole"]["rows"]
    fig, axes = plt.subplots(1, 2, figsize=(5.75, 2.75), sharey=True)
    for ax, k, t in zip(axes, ("mean", "max"), ("Mean width", "Largest width")):
        for e in MARK:
            q = [r for r in rows if r["edge"] == e]
            ax.scatter([r["t"] / 60 for r in q], [r[k + "_seen"] - r[k + "_fit"] for r in q], s=24, marker=MARK[e], facecolors="white" if e != "CT012_4" else MID, edgecolors=DARK, lw=.8, zorder=3, label=e)
        m = d["whole"]["all"]["on_" + k]["mean"]
        ax.axhline(m, color="#b4511f", lw=1.6, zorder=2)
        ax.axhline(15, color=LIGHT, lw=.8, ls=(0, (4, 3)))
        ax.set_title(f"{t}, average {m} µm", fontsize=10, loc="left")
        ax.set(xlabel="Time in cut (min)", ylim=(-1.5, 37), xlim=(0, 14.5))
        ax.grid(axis="y", color="#e6e8ea", lw=.55)
    axes[0].set_ylabel("Effect of the metal (µm)")
    axes[0].legend(loc="upper left", fontsize=9, handletextpad=.2)
    fig.subplots_adjust(wspace=.08)
    finish(fig, "whole")


def pair():
    """CT012_4 at 90 s and 120 s, the practice pair. Strips are aligned on the surface texture away from the edge."""
    import pickle
    import cv2, numpy as np, matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans"})
    N = {r["name"]: r for r in pickle.load(open(HERE.parents[2] / "data/public/extradrey-flank/strips.pkl", "rb"))}
    q = next(q for q in json.loads((HERE / "natural.json").read_text())["candidates"] if q["photo"] == "CT012_4_90s_FF")
    A, B = N[q["photo"]], N[q["next"]["photo"]]
    (dx, dy), W, H = q["next"]["shift"], A["strip"].shape[1], 118
    w = lambda im, f=0: cv2.warpAffine(im, np.float32([[1, 0, -dx], [0, 1, -dy]]), (W, 256), flags=cv2.INTER_NEAREST if f else cv2.INTER_LINEAR)
    fig, ax = plt.subplots(2, 1, figsize=(5.8, 2.55), sharex=True)
    for x, im, m, t in ((ax[0], A["strip"], A["mask_strip"], "90 s, metal marked"), (ax[1], w(B["strip"]), w(B["mask_strip"], 1), "120 s, next visit")):
        x.imshow(cv2.cvtColor(im[:H], cv2.COLOR_BGR2RGB), extent=(0, 2 * W, 2 * (H - 16), -32), aspect="equal")
        worn = (m == 85) | (m == 255)
        lo = np.where(worn.any(0), 256 - worn[::-1].argmax(0), np.nan).astype(float)
        x.plot(np.arange(W) * 2, (lo - 16) * 2, color="white", lw=.9)
        for s in np.flatnonzero(np.diff(np.r_[0, A["mask_adh"].astype(int), 0]) == 1):
            e = s + np.argmin(np.r_[A["mask_adh"][s:], False])
            if e - s >= 8:
                x.plot([2 * s, 2 * e], [-24, -24], color="#ff9d2e", lw=3, solid_capstyle="butt")
        x.set_xlim(0, 1500)
        x.set_yticks([0, 100, 200])
        x.set_title(t, fontsize=10, loc="left", pad=3)
    ax[1].set_xlabel("Position along the edge (µm)")
    fig.supylabel("Depth (µm)", fontsize=10, x=.02)
    fig.subplots_adjust(left=.12, right=.995, top=.92, bottom=.17, hspace=.32)
    fig.savefig(OUT / "pair.jpg", dpi=300, pil_kwargs={"quality": 90})


if __name__ == "__main__":
    if "--extract" in sys.argv:
        extract()
    n, a = check()
    if "--plot" in sys.argv:
        draw(n, a)
    if "--pair" in sys.argv:
        pair()
