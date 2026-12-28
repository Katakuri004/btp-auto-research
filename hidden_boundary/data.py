"""Labelled records, insert-level folds and the training stream."""
import pickle, re, sys, zipfile
from pathlib import Path
import cv2, numpy as np, torch

sys.path.insert(0, str(Path(__file__).parent))
import simulate as S
from strip import PAD, UM

ROOT = Path(__file__).resolve().parents[1] / "data/public"
ROWS, CROP, FOLDS = 256, 512, 5


def workbook():
    """{(edge, end time s): VB_Max µm} from the published workbook."""
    x = zipfile.ZipFile(ROOT / "extradrey-v1/workbook.xlsx").read("xl/worksheets/sheet1.xml").decode()
    out = {}
    for row in re.findall(r"<row [^>]*>(.*?)</row>", x, re.S):
        c = {}
        for ref, body in re.findall(r'<c r="([A-Z]+)\d+"[^>]*?(?:/>|>(.*?)</c>)', row, re.S):
            v = re.search(r"<(?:v|t)[^>]*>([^<]*)<", body or "")
            c[ref] = v[1] if v else ""
        try:
            out[(c["N"], round(float(c["R"])))] = float(c["AG"])
        except (KeyError, ValueError):
            pass
    return out


def load(silver=True):
    """Records with y (rows from the edge), ok, human flag. Machine traces pass the gate in `gate`."""
    vb = workbook()
    out = []
    for r in pickle.load(open(ROOT / "extradrey-flank/strips.pkl", "rb")):
        if "drop" in r or r["t"] <= 0 or r["inlier"] < .3:
            continue
        r["vb"] = vb.get((r["edge"], round(r["t"])))
        if r["has_mask"]:
            r["y"], r["ok"], r["human"] = r["mask_y"], r["mask_ok"], True
            if r["ok"].mean() < .3:
                continue
        elif silver and gate(r):
            r["y"], r["ok"], r["human"] = r["trace_y"], r["trace_ok"], False
        else:
            continue
        for k in ("trace_y", "trace_ok", "mask_y", "mask_ok", "mask_adh", "mask_strip"):
            r.pop(k, None)
        out.append(r)
    return out


def gate(r):
    """Machine traces are used for training only, and only when consistent with the published VB_Max."""
    if not r["vb"] or r["trace_ok"].mean() < .35:
        return False
    top = UM * np.percentile(r["trace_y"][r["trace_ok"]], 98)
    return .6 * r["vb"] <= top <= 1.1 * r["vb"] + 10


def folds(records, k, seed=20261228):
    """(train, calibration, test) parent sets for fold k. Human-labelled parents are spread first."""
    hum = sorted({r["parent"] for r in records if r["human"]})
    rest = sorted({r["parent"] for r in records} - set(hum))
    rng = np.random.default_rng(seed)
    order = [hum[i] for i in rng.permutation(len(hum))] + [rest[i] for i in rng.permutation(len(rest))]
    g = [set(order[i::FOLDS]) for i in range(FOLDS)]
    te, ca = g[k], g[(k + 1) % FOLDS]
    return set(order) - te - ca, ca, te


def to_input(im):
    """uint8 BGR ROWS x W -> 4 x ROWS x W float tensor (ImageNet-normalised RGB, depth coordinate)."""
    x = im[..., ::-1].astype(np.float32) / 255
    x = (x - np.array([.485, .456, .406], np.float32)) / np.array([.229, .224, .225], np.float32)
    d = np.broadcast_to(((np.arange(ROWS) - PAD) / 120 - 1)[:, None].astype(np.float32), im.shape[:2])
    return torch.from_numpy(np.concatenate([x.transpose(2, 0, 1), d[None]]).copy())


class Stream(torch.utils.data.IterableDataset):
    """Endless random crops with augmentation and simulated patches."""

    def __init__(self, records, seed, p_patch=.9):
        self.r, self.seed, self.p = records, seed, p_patch
        self.tex = S.bank(records)
        n = {}
        for r in records:
            n[r["parent"]] = n.get(r["parent"], 0) + 1
        w = np.array([(1 if r["human"] else .35) / np.sqrt(n[r["parent"]]) for r in records])
        self.w = w / w.sum()

    def __iter__(self):
        cv2.setNumThreads(1)
        i = torch.utils.data.get_worker_info()
        rng = np.random.default_rng([self.seed, i.id if i else 0])
        while True:
            yield self.sample(rng)

    def sample(self, rng):
        r = self.r[rng.choice(len(self.r), p=self.w)]
        W = r["strip"].shape[1]
        if W > CROP:
            a = rng.integers(0, W - CROP + 1)
            im, y, ok = r["strip"][:, a:a + CROP].copy(), r["y"][a:a + CROP].copy(), r["ok"][a:a + CROP].copy()
        else:
            q = CROP - W
            im = np.pad(r["strip"], ((0, 0), (0, q), (0, 0)))
            y, ok = np.pad(r["y"], (0, q)), np.pad(r["ok"], (0, q))
        # depth stretch about the edge plus a small datum shift, applied to picture and label together
        s, d = np.exp(rng.uniform(-.25, .25)), rng.uniform(-5, 5)
        M = np.float32([[1, 0, 0], [0, s, PAD - s * PAD + d]])
        im = cv2.warpAffine(im, M, (CROP, ROWS), flags=cv2.INTER_LINEAR)
        y = y * s + d
        ok = ok & (y > -PAD + 6) & (y < ROWS - PAD - 8)
        if rng.random() < .5:
            im, y, ok = im[:, ::-1], y[::-1], ok[::-1]
        cov = np.zeros(im.shape[:2], bool)
        if rng.random() < self.p:
            im, cov = S.paste(im, self.tex, rng)
        hid = S.hidden(cov, y, ok)
        q = np.clip(np.round(y).astype(int) + PAD, 0, ROWS - 1)
        near = cov[q, np.arange(CROP)] & ~hid                   # partly covered: visibility undefined
        f = im.astype(np.float32) / 255
        f = np.clip(f, 0, 1) ** np.exp(rng.uniform(-.3, .3)) * rng.uniform(.75, 1.3, 3) * rng.uniform(.8, 1.25)
        if rng.random() < .3:
            g = f.mean(2, keepdims=True)
            f = g + (f - g) * rng.uniform(0, 1)
        if rng.random() < .3:
            f = cv2.GaussianBlur(f, (0, 0), rng.uniform(.4, 1.5))
        f = f + rng.normal(0, rng.uniform(0, .03), f.shape)
        im = (np.clip(f, 0, 1) * 255).astype(np.uint8)
        return (to_input(im), torch.from_numpy(y.astype(np.float32).copy() + PAD), torch.from_numpy(ok.copy()),
                torch.from_numpy(hid.copy()), torch.from_numpy(ok & ~near), torch.tensor(1. if r["human"] else .5))
