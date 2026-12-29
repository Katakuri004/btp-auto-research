"""Pictures that should not give an outline, tool pictures from other set-ups, and harder versions of real test photographs.

Usage: .venv/Scripts/python wear_outline_app/tests/make_odd.py <output folder>
Writes PNG or JPEG files and list.json: {file, group, pxPerUm, base, H}. H maps base pixels to the new picture.
Groups: unrelated (no cutting tool), other-tool (a tool, but not a turning flank in this view), changed (a real test photograph, changed),
limit (black, tiny, very large).
"""
import glob, json, subprocess, sys, zipfile
from pathlib import Path
import cv2, numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from make_samples import desk

R = np.random.default_rng(3)
OUT = Path(sys.argv[1])
L = []


def put(name, im, group, px=None, base=None, H=None, q=None):
    f = name + (".jpg" if q else ".png")
    cv2.imwrite(str(OUT / f), im, [cv2.IMWRITE_JPEG_QUALITY, q] if q else [])
    L.append({"file": f, "group": group, "pxPerUm": px, "base": base, "H": None if H is None else np.asarray(H, float).tolist()})


def noise(h, w, s, sy=None):
    q = cv2.GaussianBlur(R.standard_normal((h, w)).astype(np.float32), (0, 0), sigmaX=s, sigmaY=sy or s)
    return (q - q.mean()) / q.std()


def u8(x):
    return np.clip(x, 0, 255).astype(np.uint8)


def drawn():
    h, w = 1536, 2048
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    grey = lambda g: u8(np.repeat(np.asarray(g, np.float32)[..., None], 3, 2))
    yield "white-noise", R.integers(0, 256, (h, w, 3), np.uint8)
    yield "smooth-colours", u8(np.stack([x / w * 255, y / h * 255, 128 + 0 * x], 2))
    yield "stripes", grey(127 + 120 * np.sign(np.sin((x + .4 * y) / 24)))
    yield "checkerboard", grey(255 * ((x // 128 + y // 128) % 2))
    yield "clouds", u8(np.stack([200 + 0 * x, 160 + 30 * noise(h, w, 90), 130 + 45 * noise(h, w, 90)], 2))
    yield "concrete", grey(130 + 14 * noise(h, w, 1.2) + 10 * noise(h, w, 12) + 8 * noise(h, w, 80))
    wood = 150 + 30 * np.sin((x + 30 * noise(h, w, 30, 260)) / 11) + 8 * noise(h, w, 1, 14)
    yield "wood", u8(np.stack([wood * .5, wood * .75, wood * 1.1], 2))
    # night scenes: a textured object against a dark, smooth background, like the real photographs
    moon = np.hypot(x - 1000, y - 760) < 560
    yield "moon", grey(np.where(moon, 150 + 25 * noise(h, w, 25) + 12 * noise(h, w, 1.5), 6))
    ridge = 700 + 90 * noise(h, w, 160)[700] + 12 * noise(h, w, 9)[701]
    land = y > ridge[None]
    g = 26 * noise(h, w, 1.5) + 16 * noise(h, w, 20)
    yield "hills-and-sky", u8(np.where(land[..., None], np.stack([40 + .4 * g, 95 + g, 70 + .8 * g], 2), np.stack([225 - y * .03, 190 - y * .05, 140 + y * .02], 2)))
    slope = x < 620 + .55 * y
    lawn = 34 * noise(h, w, 1.3) + 14 * noise(h, w, 9)
    yield "grass-at-night", u8(np.where(slope[..., None], np.stack([40 + .3 * lawn, 120 + lawn, 70 + .6 * lawn], 2), 9))
    bricks = 120 + 10 * noise(h, w, 1.4) - 70 * (((y % 64) < 7) | (((x + 80 * ((y // 64) % 2)) % 160) < 7))
    yield "brick-wall-corner", u8(np.where((x < 1100 - .1 * y)[..., None], np.stack([bricks * .5, bricks * .65, bricks * 1.3], 2), np.stack([210 - 0 * y, 170 + 0 * y, 120 + 0 * y], 2)))
    cloth = 110 + 35 * np.sin(x / 3.2) * np.sin(y / 3.2) + 6 * noise(h, w, 2)
    yield "cloth-on-table", u8(np.where((x + .8 * y < 1700)[..., None], np.stack([cloth * 1.2, cloth * .6, cloth * .5], 2), 35))
    coin = np.full((h, w, 3), 30, np.uint8)
    for r, c in ((520, (60, 130, 180)), (480, (80, 160, 215)), (300, (60, 130, 190))):
        cv2.circle(coin, (1024, 768), r, c, -1, cv2.LINE_AA)
    cv2.putText(coin, "10", (880, 850), cv2.FONT_HERSHEY_TRIPLEX, 7, (40, 90, 140), 18, cv2.LINE_AA)
    yield "coin", u8(coin + 7 * noise(h, w, 1)[..., None])
    p = np.full((h, w, 3), 255, np.uint8)
    for k in range(30):
        cv2.putText(p, "The quick brown fox jumps over the lazy dog. Line %d of a page." % k, (90, 90 + 48 * k), 0, 1.25, (20, 20, 20), 2, cv2.LINE_AA)
    yield "text-page", p
    t = np.full((h, w, 3), 24, np.uint8)
    for k in range(34):
        cv2.putText(t, "%03d  def step_%d(x):  return x * %d + %d  # code" % (k, k, k, 7 * k), (30, 50 + 43 * k), 0, 1, [(180, 220, 120), (120, 180, 230), (200, 200, 200)][k % 3], 2, cv2.LINE_AA)
    yield "code-screenshot", t
    s = np.full((h, w, 3), 245, np.uint8)
    for k in range(40):
        c = tuple(int(v) for v in R.integers(0, 255, 3)); a, b = R.integers(0, [w, h], (2, 2))
        cv2.rectangle(s, a.tolist(), b.tolist(), c, -1) if k % 2 else cv2.circle(s, a.tolist(), int(R.integers(20, 220)), c, -1, cv2.LINE_AA)
    yield "shapes", s


def crops():
    d = ROOT / "docs"
    for n, f in (("plot-1", "bachelors-proposal-v3/figures/e02_halfwidth_vs_n.png"), ("plot-2", "bachelors-proposal-v3/figures/e13_roc_calibration_cost.png"),
                 ("plot-3", "bachelors-proposal-v3/figures/e10_mechanisms_bias_coverage.png"), ("flowchart", "bachelors-proposal-v3/figures/fig_decision_flowchart.png"),
                 ("drawing", "bachelors-proposal-v3/figures/fig_geometry_zoneb.png"), ("surface-maps", "bachelors-proposal/figures/fig005.png")):
        yield n, cv2.imread(str(d / f)), "unrelated"
    im = cv2.imread(str(ROOT / "experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits/training-curves.png"))
    yield "plot-4", im, "unrelated"
    for k, (n, page) in enumerate((("thesis-page", 12), ("thesis-page-2", 20))):
        subprocess.run(["pdftoppm", "-r", "130", "-f", str(page), "-l", str(page), "-png", str(next((ROOT / "output/pdf").glob("*V8.pdf"))), str(OUT / f"pg{k}")], check=True)
        f = next(OUT.glob(f"pg{k}*.png"))
        yield n, cv2.imread(str(f)), "unrelated"
        f.unlink()
    # electron microscope pictures of a turning insert (SEM), and tools seen in other ways
    sem = cv2.imread(str(d / "bachelors-proposal-v8/figures/steel.jpg"))
    yield "sem-1", sem[8:525, 205:738], "other-tool"
    yield "sem-2", sem[8:525, 742:1320], "other-tool"
    yield "sem-surface", sem[535:975, 5:490], "unrelated"
    m = cv2.imread(str(ROOT / "v3/data/contact_sheets/nonastreda_samples.png"))
    yield "milling-1", cv2.resize(m[165:283, 14:390], None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC), "other-tool"
    yield "milling-2", cv2.resize(m[505:622, 410:785], None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC), "other-tool"
    m = cv2.imread(str(ROOT / "v3/data/contact_sheets/elte_tcm_46k_samples.png"))
    yield "drill-1", cv2.resize(m[90:365, 40:360], None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC), "other-tool"
    yield "drill-2", cv2.resize(m[765:1040, 850:1170], None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC), "other-tool"
    z = zipfile.ZipFile(ROOT / "data/public/zenodo-19239341/images.zip")
    for k, n in enumerate(sorted(z.namelist())[::35][:8]):
        yield f"insert-overview-{k + 1}", cv2.imdecode(np.frombuffer(z.read(n), np.uint8), 1), "other-tool"
    z = zipfile.ZipFile(ROOT / "data/public/ctu-20696006/Experimental_machining_dataset.zip")
    for p in ("EDM", "Grinding", "Laser", "REDM"):
        for v in ("Flank", "RakeFace"):
            n = f"Experimental_machining_dataset/{p}_PCBN/01/Tool_cutting_performance/Tool_wear/{v}WearMeasurement.png"
            yield f"pcbn-{v.lower()}-{p.lower()}", cv2.imdecode(np.frombuffer(z.read(n), np.uint8), 1), "other-tool"


def changed(i, im, px):
    h, w = im.shape[:2]
    I = np.eye(3)
    rot = {"rot90": (cv2.ROTATE_90_CLOCKWISE, [[0, -1, h - 1], [1, 0, 0], [0, 0, 1]]), "rot180": (cv2.ROTATE_180, [[-1, 0, w - 1], [0, -1, h - 1], [0, 0, 1]]),
           "rot270": (cv2.ROTATE_90_COUNTERCLOCKWISE, [[0, 1, 0], [-1, 0, w - 1], [0, 0, 1]])}
    yield "same", im, px, I
    for n, (c, H) in rot.items():
        yield n, cv2.rotate(im, c), px, H
    yield "mirrored", im[:, ::-1], px, [[-1, 0, w - 1], [0, 1, 0], [0, 0, 1]]
    k = 800 / w
    yield "small800", cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), px * k, np.diag([k, k, 1])
    yield "bright", u8(im * 1.6), px, I
    yield "dark", u8(im * .45), px, I
    yield "very-dark", u8(im * .2), px, I
    yield "gamma-hazy", u8(255 * (im / 255.) ** .6 * .85 + 30), px, I
    yield "blur3", cv2.GaussianBlur(im, (0, 0), 3), px, I
    yield "blur6", cv2.GaussianBlur(im, (0, 0), 6), px, I
    a, b = int(.2 * w), int(.15 * h)
    yield "crop", im[b:b + int(.7 * h), a:a + int(.65 * w)], px, [[1, 0, -a], [0, 1, -b], [0, 0, 1]]
    yield "grey", cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR), px, I
    yield "sensor-noise", u8(im + R.normal(0, 12, im.shape)), px, I
    q = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    H = cv2.getPerspectiveTransform(q, np.float32([[.06 * w, .05 * h], [.93 * w, .0], [w, .95 * h], [.0, h]]))
    p = cv2.warpPerspective(im, H, (w, h), borderValue=(20, 20, 20))
    yield "phone", u8(cv2.GaussianBlur(p, (0, 0), 1.2) * .9 + 14 + R.normal(0, 4, im.shape)), px, H
    H = cv2.getRotationMatrix2D((w / 2, h / 2), 20, 1)
    yield "tilt20", cv2.warpAffine(im, H, (w, h), borderValue=(0, 0, 0)), px, np.vstack([H, [0, 0, 1]])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for n, im in drawn():
        put(n, im, "unrelated", q=92)
    put("desk", desk(), "unrelated", q=88)
    for n, im, g in crops():
        put(n, im, g, q=94)
    for s in json.load(open(HERE.parent / "samples/samples.json", encoding="utf-8")):
        if s["id"] in ("typical-ct012", "typical-ct002", "typical-ct011", "late-wear"):
            im = cv2.imread(str(HERE.parent / s["file"]))
            for n, v, px, H in changed(s["id"], im, s["pxPerUm"]):
                put(f"{s['id']}--{n}", v, "changed", px, s["id"], H, q=94)
            cv2.imwrite(str(OUT / "x.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 30])
            put(f"{s['id']}--jpeg30", cv2.imread(str(OUT / "x.jpg")), "changed", s["pxPerUm"], s["id"], np.eye(3), q=94)
            (OUT / "x.jpg").unlink()
    im = cv2.imread(str(HERE.parent / "samples/typical-ct012.jpg"))
    put("black", np.zeros((1536, 2048, 3), np.uint8), "limit")
    put("white", np.full((1536, 2048, 3), 255, np.uint8), "limit")
    put("tiny-1x1", np.full((1, 1, 3), 90, np.uint8), "limit")
    put("tiny-16x12", cv2.resize(im, (16, 12), interpolation=cv2.INTER_AREA), "limit", .99055 / 128)
    put("tiny-120x90", cv2.resize(im, (120, 90), interpolation=cv2.INTER_AREA), "limit", .99055 * 120 / 2048)
    put("small-320x240", cv2.resize(im, (320, 240), interpolation=cv2.INTER_AREA), "limit", .99055 * 320 / 2048)
    put("strip-3000x40", im[700:740].repeat(2, 1)[:, :3000], "limit", .99055)
    k = 8000 / 2048
    put("large-8000x6000", cv2.resize(im, (8000, 6000), interpolation=cv2.INTER_CUBIC), "limit", .99055 * k, q=85)
    json.dump(L, open(OUT / "list.json", "w"), indent=0)
    print(len(L), {g: sum(x["group"] == g for x in L) for g in ("unrelated", "other-tool", "changed", "limit")})
