"""Write samples/*.jpg and samples/samples.json by the fixed rule in tests/README.md. Run after reference.py.

Usage: .venv/Scripts/python wear_outline_app/tests/make_samples.py
"""
import json, sys
from pathlib import Path
import cv2, numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from reference import DATA, S, T, curve, scale

OUT, MAXW = HERE.parent / "samples", 2048


def median_pick(rows, insert, view):
    q = sorted((r for r in rows if r["insert"] == insert and r["view"] == view and r["t"] > 0 and r.get("scored", 0) >= 20), key=lambda r: r["mae_um"])
    return q[(len(q) - 1) // 2]


def desk():
    """A drawn desk with a coffee cup, a pencil and a coin. No part of it is a photograph."""
    r, (h, w) = np.random.default_rng(7), (1200, 1600)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n = lambda sx, sy: (lambda q: (q - q.mean()) / q.std())(cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), sigmaX=sx, sigmaY=sy))
    g = .5 + .5 * np.sin((y + 26 * n(260, 40)) / 9)
    im = np.stack([62 + 26 * g, 104 + 34 * g, 158 + 38 * g], 2) + 7 * n(30, 1.2)[..., None] + 3 * n(.7, .7)[..., None]
    im[np.abs(y - 610 - 2 * n(200, 200)) < 3] *= .45
    d = np.hypot(x - 1040, y - 520)
    def disc(cx, cy, rad, col, soft=1.5):
        a = np.clip((rad - np.hypot(x - cx, y - cy)) / soft, 0, 1)[..., None]
        im[:] = im * (1 - a) + np.float32(col) * a
    sh = np.clip((400 - np.hypot(x - 1080, y - 565)) / 60, 0, 1)[..., None]
    im *= 1 - .45 * sh
    cv2.ellipse(im, (1385, 640), (120, 78), 25, 0, 360, (196, 205, 210), 38, cv2.LINE_AA)
    disc(1040, 520, 330, (205, 213, 218)); disc(1040, 520, 300, (232, 237, 240)); disc(1040, 520, 268, (28, 48, 86))
    a = (np.clip((268 - d) / 60, 0, 1) * .35)[..., None]
    im[:] = im * (1 - a) + np.float32((38, 72, 128)) * a
    cv2.ellipse(im, (970, 440), (90, 40), -35, 0, 360, (92, 128, 178), -1, cv2.LINE_AA)
    disc(330, 930, 88, (70, 130, 170)); disc(330, 930, 74, (88, 158, 198)); disc(330, 930, 40, (70, 135, 176))
    cv2.fillPoly(im, [np.int32([(150, 250), (640, 130), (652, 172), (162, 292)])], (40, 170, 230), cv2.LINE_AA)
    cv2.fillPoly(im, [np.int32([(640, 130), (735, 128), (652, 172)])], (170, 205, 228), cv2.LINE_AA)
    cv2.fillPoly(im, [np.int32([(705, 129), (735, 128), (708, 144)])], (40, 40, 45), cv2.LINE_AA)
    v = 1 - .35 * (np.hypot(x - w / 2, y - h / 2) / 1000) ** 2
    return np.clip(cv2.GaussianBlur(im, (0, 0), 1) * v[..., None] + 2.5 * r.standard_normal(im.shape), 0, 255).astype(np.uint8)


if __name__ == "__main__":
    rows = json.load(open(HERE / "reference.json"))["rows"]
    worn = [r for r in rows if r["t"] > 0 and r.get("scored", 0) >= 20]
    get = lambda n: next(r for r in rows if r["name"] == n)
    pick = [("typical-ct012", median_pick(rows, "CT012", "FF"), "Typical result, 150x"),
            ("late-wear", max((r for r in worn if r["insert"] == "CT012" and r["view"] == "FFL"), key=lambda r: r["t"]), "Late wear, 100x"),
            ("early-wear", min((r for r in worn if r["name"].startswith("CT002_2") and r["view"] == "FF"), key=lambda r: r["t"]), "Early wear, 150x"),
            ("metal-at-edge", max((r for r in worn if r["view"] == "FF"), key=lambda r: r["adhesion_share"]), "Metal stuck at the edge, 150x"),
            ("typical-ct002", median_pick(rows, "CT002", "FFL"), "Typical result, 100x"),
            ("typical-ct011", median_pick(rows, "CT011", "FF"), "Typical result on a third insert, 150x"),
            ("hard-case", max(worn, key=lambda r: r["mae_um"]), "Hard case, 100x"),
            ("unworn", get("CT012_4_0s_FF"), "New edge with no wear, 150x")]
    note = {"typical-ct012": "The middle result of this insert: half of its 150x photographs did better, half did worse.",
            "late-wear": "The last photograph of this edge.",
            "early-wear": "The first photograph after cutting began.",
            "metal-at-edge": "Metal from the workpiece covers about half of this edge. The dataset authors gave no wear border there.",
            "typical-ct002": "The middle result of this insert at 100x.",
            "typical-ct011": "The middle result of this insert at 150x.",
            "hard-case": "The largest error of all test photographs. The model stops too early, by about {mae:.0f} \u00b5m on average.",
            "unworn": "This edge has not cut yet. The model still draws a band about {mean:.0f} \u00b5m wide, which is wrong."}
    OUT.mkdir(exist_ok=True)
    out = []
    for i, r, title in pick:
        im = cv2.imread(str(DATA / "files" / f"{r['name']}.jpg"))
        mask = cv2.imread(str(DATA / "files" / f"{r['name']}_mask.png"), 0)
        px = scale(r["insert"], r["view"])
        S.PX_UM[r["view"]] = px
        s = S.straighten(im, r["view"], mask)
        C, N = curve(S.edge_datum(im), px)
        y, ok, _ = T.from_mask(s["mask"], s["valid"])
        k = min(1, MAXW / im.shape[1])
        human = gaps = None
        if ok.any():
            c = np.flatnonzero(ok)[::2]
            human = np.round((C + (y * px * S.UM)[:, None] * N)[c] * k, 1).tolist()
            gaps = (np.flatnonzero(np.diff(c) > 4) + 1).tolist()          # the line must be broken before these points
        if k < 1:
            im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        q = 88
        while True:
            cv2.imwrite(str(OUT / f"{i}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, q])
            n = (OUT / f"{i}.jpg").stat().st_size
            if n < 9e5 or q < 70:
                break
            q -= 3
        print(i, r["name"], "mae", r.get("mae_um"), "q", q, "bytes", n, "human", human and len(human), "gaps", gaps and len(gaps))
        out.append({"id": i, "file": f"samples/{i}.jpg", "title": title, "insert": r["insert"], "edge": r["name"].rsplit("_", 2)[0],
                    "time_s": int(r["t"]) if r["t"] == int(r["t"]) else r["t"], "magnification": {"FF": "150x", "FFL": "100x"}[r["view"]],
                    "pxPerUm": round(px * k, 5), "seenInTraining": False,
                    "note": note[i].format(mae=r.get("mae_um", 0), mean=r["net_mean_um"]), "human": human, "humanGaps": gaps,
                    "source": r["name"]})
    cv2.imwrite(str(OUT / "not-a-tool.jpg"), desk(), [cv2.IMWRITE_JPEG_QUALITY, 88])
    out.append({"id": "not-a-tool", "file": "samples/not-a-tool.jpg", "title": "Not a cutting tool", "insert": None, "edge": None, "time_s": None,
                "magnification": None, "pxPerUm": None, "seenInTraining": False,
                "note": "A drawing of a desk with a cup. The page should refuse it.", "human": None, "humanGaps": None, "source": "drawn by tests/make_samples.py"})
    (OUT / "samples.json").write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False).replace("},{", "},\n{"), encoding="utf-8")
