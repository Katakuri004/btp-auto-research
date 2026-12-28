"""Labelled records, insert-level folds and the training stream."""
import pickle, re, sys, zipfile
from pathlib import Path
import cv2, numpy as np, torch

sys.path.insert(0, str(Path(__file__).parent))
import simulate as S
from baselines import linear
from strip import PAD, UM

ROOT = Path(__file__).resolve().parents[1] / "data/public"
ROWS, CROP, FOLDS = 256, 512, 7
HUMAN = ("CT001", "CT002", "CT003", "CT004", "CT005", "CT006", "CT013")   # inserts with author masks, cross-validated
LOCKED = {"CT011", "CT012"}       # author masks too, but fetched after the design was fixed: final test only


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
    if r["parent"] < "CT013" or not r["vb"] or r["trace_ok"].mean() < .35:   # traces fail on the earlier photo types
        return False
    top = UM * np.percentile(r["trace_y"][r["trace_ok"]], 98)
    return .6 * r["vb"] <= top <= 1.1 * r["vb"] + 10


# Test insert -> two calibration inserts. There are three photograph types: CT001-003, CT004-006 and CT013 onwards.
# Where possible one calibration insert shares the type of the test insert, and at least one insert of every type
# stays in training (for the third type through machine-traced CT015, CT017, CT018 and CT033).
SPLIT = {"CT001": ("CT002", "CT013"), "CT002": ("CT003", "CT013"), "CT003": ("CT002", "CT013"), "CT004": ("CT005", "CT013"),
         "CT005": ("CT006", "CT013"), "CT006": ("CT005", "CT013"), "CT013": ("CT006", "CT003")}


def folds(records, k):
    """(train, calibration, test) insert sets for fold k. Each human-labelled insert is tested once."""
    te = HUMAN[k]
    ca = set(SPLIT[te])
    return {r["parent"] for r in records} - {te} - ca - LOCKED, ca, {te}


def to_input(im, prior=None, augment=False):
    """uint8 BGR batch B x ROWS x W x 3 -> B x 5 x ROWS x W on im's device.

    Channels: normalised RGB, depth coordinate, first guess. `prior` (B x W rows, nan = none) is drawn as a soft line.
    """
    x = im.flip(-1).permute(0, 3, 1, 2).float() / 255
    B, _, H, W = x.shape
    u = lambda lo, hi, *s: torch.rand(B, *s, device=x.device) * (hi - lo) + lo
    if augment:
        x = x.clamp(min=1e-4) ** u(-.3, .3, 1, 1, 1).exp() * u(.75, 1.3, 3, 1, 1) * u(.8, 1.25, 1, 1, 1)
        g = x.mean(1, keepdim=True)
        k = torch.where(u(0, 1, 1, 1, 1) < .3, u(0, 1, 1, 1, 1), torch.ones(B, 1, 1, 1, device=x.device))
        x = g + (x - g) * k
        w = torch.where(u(0, 1, 1, 1, 1) < .3, u(0, 1, 1, 1, 1), torch.zeros(B, 1, 1, 1, device=x.device))
        x = x * (1 - w) + torch.nn.functional.avg_pool2d(x, 3, 1, 1, count_include_pad=False) * w
        x = (x + torch.randn_like(x) * u(0, .03, 1, 1, 1)).clamp(0, 1)
    x = (x - x.new_tensor([.485, .456, .406])[:, None, None]) / x.new_tensor([.229, .224, .225])[:, None, None]
    d = ((torch.arange(H, device=x.device) - PAD) / 120 - 1).float()[None, None, :, None].expand(B, 1, H, W)
    g = torch.zeros(B, 1, H, W, device=x.device)
    if prior is not None:
        r = torch.arange(H, device=x.device).float()[None, :, None]
        g = torch.nan_to_num(torch.exp(-(r - prior[:, None]) ** 2 / 18), nan=0.)[:, None]
    return torch.cat([x, d, g], 1)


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
        # first guess: interpolation across the gap from a visible boundary read with realistic error
        prior = np.full(CROP, np.nan, np.float32)
        vis = ok & ~hid & ~near
        if rng.random() < .65 and vis.sum() > 20:
            read = y + rng.uniform(0, 5) * S._noise(CROP, rng.uniform(5, 40), rng)
            gap = cov.any(0)
            prior[gap] = linear(read, vis & ~gap)[gap] + PAD
        return (torch.from_numpy(im.copy()), torch.from_numpy(prior), torch.from_numpy(y.astype(np.float32).copy() + PAD), torch.from_numpy(ok.copy()),
                torch.from_numpy(hid.copy()), torch.from_numpy(ok & ~near), torch.tensor(1. if r["human"] else .5))
