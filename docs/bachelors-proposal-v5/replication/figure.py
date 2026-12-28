"""Recompute panel summaries from the bundled inputs. Regenerate the plot with --plot."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent

def check():
    d = json.loads((HERE / "inputs.json").read_text())
    assert list(d["edges"]) == ["CT017_1", "CT018_1", "CT019_1"]
    pairs = list(d["edges"].values())
    counts = [(sum(x["supported"] for x in p), len(p)) for p in pairs]
    assert counts == [(1, 14), (6, 15), (0, 20)]
    g = d["geometry"]
    assert g["target_area_um2"] == 24000 and g["w_true_um"] == 250
    values = []
    for i, fraction in [(0, 0), (5, -1), (4, .5), (3, 1), (2, 1)]:
        c = g["cases"][i]
        assert abs(c["area_um2"]/24000-1) < .00251
        shift = round(fraction*c["height_um"]*c["n_obscured_stations"]/11, 3)
        assert shift == c["delta_w_geom_st11_um"]
        values.append(shift)
    print("Visit matches:", counts, "Total: 7/49. Model shifts (um):", values)
    return pairs, counts, values


def draw(pairs, counts, values):
    import matplotlib.pyplot as plt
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
    fig.savefig(HERE.parent / "figures/evidence.pdf", metadata={"CreationDate": None, "ModDate": None})


if __name__ == "__main__":
    data = check()
    if "--plot" in sys.argv:
        draw(*data)
