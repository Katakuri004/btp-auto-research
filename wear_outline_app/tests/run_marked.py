"""Hand-marked edges, unknown scale and odd options, on real test photographs, with the page's engine in Node.

Usage: .venv/Scripts/python wear_outline_app/tests/run_marked.py <out.json>
The two marked points come from the authors' mask: the outer tool edge at the first and last tenth of the edge length.
"""
import json, sys
from pathlib import Path
import cv2, numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from reference import DATA, NAME, S, T, curve, scale
from run_engine import Child
from score import normals, read_mask


def truth(name):
    m = NAME.fullmatch(name + ".jpg")
    im, mask = cv2.imread(str(DATA / "files" / f"{name}.jpg")), cv2.imread(str(DATA / "files" / f"{name}_mask.png"), 0)
    px = scale(m[1], m[4])
    S.PX_UM[m[4]] = px
    C, N = curve(S.edge_datum(im), px)
    M, v = read_mask(mask, C, N, px)
    top = (M > 0).argmax(0) - S.PAD
    q = np.flatnonzero((M > 0).any(0) & (M[0] == 0) & v[0] & v[60])
    E = C + (top * px * 2)[:, None] * N
    a, b = q[len(q) // 10], q[-len(q) // 10]
    return im, mask, px, E[a], E[(a + b) // 2 if (a + b) // 2 in q else q[len(q) // 2]], E[b], N[(a + b) // 2]


def error(j, mask, px, ppu):
    if not j.get("edge"):
        return None
    e, b = np.array(j["edge"]), np.array(j["border"])
    n = normals(e, b)
    M, v = read_mask(mask, e, n, px)
    y, ok, _ = T.from_mask(M, v)
    k = ok & np.array(j["seen"], bool)
    w = ((b - e) * n).sum(1) / px
    return {"n": int(k.sum()), "mae_um": round(float(np.abs(w - 2 * y)[k].mean()), 1) if k.any() else None, "cols": len(e)}


if __name__ == "__main__":
    c, out = Child(), {}
    for name in ("CT012_4_120s_FF", "CT002_2_150s_FFL", "CT011_1_120s_FF", "CT012_4_840s_FFL", "CT002_1_62s_FF"):
        im, mask, px, A, B, C, N = truth(name)
        L = lambda *p: [np.round(q, 1).tolist() for q in p]
        inside, r = (B + 200 * N).tolist(), np.random.default_rng(1)
        jit = lambda q: q + r.normal(0, 8, 2)
        runs = {"auto": {"pxPerUm": px}, "auto, scale unknown": {"pxPerUm": None}, "2 points": {"pxPerUm": px, "edge": L(A, C)}, "2 points reversed": {"pxPerUm": px, "edge": L(C, A)},
                "2 points and tool side": {"pxPerUm": px, "edge": L(A, C), "toolSide": inside}, "3 points": {"pxPerUm": px, "edge": L(A, B, C)},
                "3 points out of order": {"pxPerUm": px, "edge": L(B, A, C)}, "2 points, 8 px hand error": {"pxPerUm": px, "edge": L(jit(A), jit(C))},
                "3 points, 8 px hand error": {"pxPerUm": px, "edge": L(jit(A), jit(B), jit(C))}, "2 points, wrong side given": {"pxPerUm": px, "edge": L(A, C), "toolSide": (B - 200 * N).tolist()},
                "2 points 5 px apart": {"pxPerUm": px, "edge": L(B, B + 3)}, "same point twice": {"pxPerUm": px, "edge": L(B, B)}, "1 point": {"pxPerUm": px, "edge": L(B)}, "no points": {"pxPerUm": px, "edge": []},
                "points outside the photograph": {"pxPerUm": px, "edge": [[-900, -900], [-500, -100]]}, "scale 0": {"pxPerUm": 0}, "scale 2x too large": {"pxPerUm": 2 * px}, "scale 2x too small": {"pxPerUm": px / 2}}
        out[name] = {}
        for k, o in runs.items():
            j = c.run(k, im, **o)
            out[name][k] = {"status": j.get("status"), "reasons": j.get("reasons"), "error": j.get("error"), "autoEdge": j.get("autoEdge"), "score": error(j, mask, px, o["pxPerUm"]) if "error" not in j else None,
                            "meanUm": (j.get("stats") or {}).get("meanUm"), "widthUmNull": j.get("widthUm") is None}
            print(name, k, out[name][k], flush=True)
    c.p.kill()
    json.dump(out, open(sys.argv[1], "w"), indent=0)
