"""Check and draw the photograph and network results added in V7. No laboratory data.

python photos.py            check the numbers quoted in Chapters 6 to 8 (standard library only)
python photos.py --plot     redraw network.pdf and edges.pdf (Matplotlib)
python photos.py --extract  rebuild network.json from the project run folder
python photos.py --pair     redraw pair.jpg from the local public photographs
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figures"
RUN = HERE.parents[2] / "experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits" if len(HERE.parents) > 2 else HERE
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
    print("Photograph and network numbers agree with the saved records.")
    for k in ("upper", "lower", "width", "picture"):
        print(k, c[k])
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

    rows = [(p, q) for p, q in sorted(n["per_insert"].items())] + sorted(n["withheld"].items())
    fig, ax = plt.subplots(figsize=(5.65, 3.35))
    for i, (p, q) in enumerate(rows):
        y = -i - (.6 if i > 6 else 0)
        ax.plot([q["hidden_mae_linear"], max(q["hidden_mae_mid"], q["hidden_mae_photo_linear"])], [y, y], color="#dcdfe1", lw=1, zorder=1)
        ax.scatter(q["hidden_mae_linear"], y, marker="|", s=70, color=MID, label="Line, supplied ends" if not i else None)
        ax.scatter(q["hidden_mae_photo_linear"], y, s=46, facecolors="white", edgecolors=DARK, zorder=3, label="Line, same photograph" if not i else None)
        ax.scatter(q["hidden_mae_mid"], y, s=17, color=DARK, zorder=4, label="Network" if not i else None)
    ax.axhline(-6.8, color=LIGHT, lw=.7, ls=":")
    ax.set(yticks=[-i - (.6 if i > 6 else 0) for i in range(9)], yticklabels=[p + (" withheld" if i > 6 else "") for i, (p, _) in enumerate(rows)],
           xlim=(0, 28), xlabel="Mean absolute error at covered positions (µm)")
    ax.grid(axis="x", color="#dcdfe1", lw=.55)
    ax.tick_params(axis="y", length=0)
    ax.legend(ncol=3, loc="lower left", bbox_to_anchor=(-.2, 1), columnspacing=1, handletextpad=.3, fontsize=9.3)
    finish(fig, "network")

    c = a["contrast"]["rows"]
    fig, axes = plt.subplots(1, 3, figsize=(5.75, 3.6), sharey=True)
    for ax, k, t in zip(axes, ("upper", "lower", "width"), ("Visible edge", "Wear border", "Apparent width")):
        for i, q in enumerate(c):
            y = -i - .8 * (q["insert"] != "CT011") - .8 * (q["insert"] == "CT013")
            ax.plot([q[k + "_clear"], q[k + "_marked"]], [y, y], color="#c9ced1", lw=1, zorder=1)
            ax.scatter(q[k + "_clear"], y, s=15, facecolors="white", edgecolors=DARK, lw=.8, zorder=3, label="Clear stretch" if not i else None)
            ax.scatter(q[k + "_marked"], y, s=15, color=DARK, zorder=4, label="Metal marked before" if not i else None)
        ax.axvline(0, color=LIGHT, lw=.8)
        ax.set(xlim=(-46, 46), xticks=[-40, 0, 40])
        ax.set_title(t, fontsize=10)
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
    axes[0].set(yticks=[-1, -11.3, -22.6], yticklabels=["CT011", "CT012", "CT013"])
    axes[1].set_xlabel("Change to the next visit (µm)")
    axes[0].legend(ncol=2, loc="lower left", bbox_to_anchor=(-.1, 1.1), handletextpad=.2, columnspacing=1.2)
    finish(fig, "edges")


def pair():
    """CT012_4 at 540 s and 570 s. Strips are aligned on the surface texture away from the edge."""
    import pickle
    import cv2, numpy as np, matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans"})
    N = {r["name"]: r for r in pickle.load(open(HERE.parents[2] / "data/public/extradrey-flank/strips.pkl", "rb"))}
    q = next(q for q in json.loads((HERE / "natural.json").read_text())["candidates"] if q["photo"] == "CT012_4_540s_FF")
    A, B = N[q["photo"]], N[q["next"]["photo"]]
    (dx, dy), W, H = q["next"]["shift"], A["strip"].shape[1], 118
    w = lambda im, f=0: cv2.warpAffine(im, np.float32([[1, 0, -dx], [0, 1, -dy]]), (W, 256), flags=cv2.INTER_NEAREST if f else cv2.INTER_LINEAR)
    fig, ax = plt.subplots(2, 1, figsize=(5.8, 2.55), sharex=True)
    for x, im, m, t in ((ax[0], A["strip"], A["mask_strip"], "540 s, metal marked"), (ax[1], w(B["strip"]), w(B["mask_strip"], 1), "570 s, next visit")):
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
