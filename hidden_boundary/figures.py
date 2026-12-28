"""Figures for the results file. Usage: python hidden_boundary/figures.py CV.json CV.pkl TAG OUTDIR"""
import json, pickle, sys
from pathlib import Path
import cv2, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from data import load
from evaluate import draws
from train import OUT
import simulate as S
from data import folds

INK, MUTE, BLUE, ORANGE, GREY = "#1f2937", "#6b7280", "#2563eb", "#d97706", "#9ca3af"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTE,
                     "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "svg.fonttype": "none"})


def per_insert(M, out):
    P = M["per_insert"]
    k = sorted(P, key=lambda p: P[p]["hidden_mae_mid"])
    fig, ax = plt.subplots(figsize=(7.2, .5 * len(k) + 1.3))
    y = np.arange(len(k))
    a, b = [[P[p][m] for p in k] for m in ("hidden_mae_mid", "hidden_mae_photo_linear")]
    ax.hlines(y, a, b, color=GREY, lw=2, zorder=1)
    ax.scatter(b, y, s=60, facecolor="white", edgecolor=ORANGE, lw=2, label="Straight line, from the photograph", zorder=2)
    ax.scatter(a, y, s=60, color=BLUE, label="Network", zorder=3)
    ax.axvline(15, color=MUTE, ls=":", lw=1.2)
    ax.text(15, len(k) - .35, " 15 µm target", color=MUTE, va="bottom", fontsize=9)
    ax.set_yticks(y, [f"{p}  ({M['photos_per_insert'][p]} photos)" for p in k])
    ax.set_xlim(0, max(a + b) * 1.1), ax.set_ylim(-.6, len(k) + .1)
    ax.set_xlabel("Mean absolute error at hidden boundary points (µm)")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(.45, -.2 - .6 / len(k)), ncol=2)
    fig.savefig(out / "error-per-insert.png", dpi=170, bbox_inches="tight"), plt.close(fig)


def curves(tag, out):
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
    for f in sorted(OUT.glob(f"{tag}-f*-s0.json")):
        j = json.loads(f.read_text())
        s = [z["step"] for z in j["log"]]
        for a, m in zip(ax, ("train_loss", "val_hidden_mae_um")):
            a.plot(s, [z[m] for z in j["log"]], lw=1.6, color=BLUE, alpha=.45)
        i = s.index(j["best_step"])
        ax[1].scatter(s[i], j["log"][i]["val_hidden_mae_um"], color=BLUE, s=26, zorder=3)
    ax[0].set_title("Training loss, one line per fold", loc="left", fontsize=10)
    ax[1].set_title("Hidden-point error on calibration inserts (µm), dot = kept", loc="left", fontsize=10)
    for a in ax:
        a.set_xlabel("Training step"), a.set_ylim(bottom=0)
    fig.savefig(out / "training-curves.png", dpi=170, bbox_inches="tight"), plt.close(fig)


def examples(allr, out, n=6):
    """One case per insert: the case whose network error is the median of that insert, so none is hand-picked."""
    pick = []
    for p in sorted({r["parent"] for r in allr}):
        c = [r for r in allr if r["parent"] == p]
        e = [np.abs(r["mid"] - r["y"])[r["h"]].mean() for r in c]
        pick.append((c[int(np.argsort(e)[len(e) // 2])], float(np.median(e))))
    R = load()
    fig, ax = plt.subplots(len(pick), 1, figsize=(10, 1.75 * len(pick)))
    for a, (r, e) in zip(np.atleast_1d(ax), pick):
        src = next(q for q in R if q["name"] == r["name"])
        _, ca, te = folds(R, r["fold"])
        tex = S.bank([q for q in R if q["human"] and q["view"] == "FF" and q["parent"] in ca] + [q for q in R if q["human"] and q["view"] == "FF" and q["parent"] == r["parent"]]) 
        im = next(i for k, i, _, _ in draws(src, tex) if k == r["draw"])
        x = np.arange(im.shape[1]) * 2
        a.imshow(im[..., ::-1], extent=(0, im.shape[1] * 2, 480, -32), aspect="equal")
        nan = lambda v, m: np.where(m, v, np.nan)
        a.plot(x, nan(r["y"], r["ok"]), color="#22d3ee", lw=1.4, label="Human label")
        a.fill_between(x, nan(r["lo"], r["h"]), nan(r["hi"], r["h"]), color="#f87171", alpha=.35, lw=0, label="Network 90% band")
        a.plot(x, nan(r["mid"], r["h"]), color="#ef4444", lw=1.8, label="Network, hidden part")
        a.plot(x, nan(r["photo_linear"], r["h"]), color="#facc15", lw=1.4, ls="--", label="Straight line, hidden part")
        a.set_ylim(300, -32), a.set_yticks([0, 200]), a.set_ylabel("Depth (µm)", fontsize=8), a.tick_params(labelsize=8)
        a.set_title(f"{r['name']}: network error {e:.0f} µm", loc="left", fontsize=9)
    np.atleast_1d(ax)[-1].set_xlabel("Position along the edge (µm)")
    fig.legend(*np.atleast_1d(ax)[0].get_legend_handles_labels(), loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(.5, -.015 - .1 / len(pick)))
    fig.tight_layout()
    fig.savefig(out / "examples.jpg", dpi=130, bbox_inches="tight", pil_kwargs={"quality": 88}), plt.close(fig)


if __name__ == "__main__":
    M, allr = json.loads(Path(sys.argv[1]).read_text()), pickle.load(open(sys.argv[2], "rb"))
    out = Path(sys.argv[4])
    out.mkdir(parents=True, exist_ok=True)
    per_insert(M, out), curves(sys.argv[3], out), examples(allr, out)
