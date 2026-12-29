"""Contact sheet: the engine's outline (yellow band, red where it says it cannot see) and the authors' wear border (cyan).

Usage: .venv/Scripts/python wear_outline_app/tests/overlay.py <results.jsonl> <sheet.jpg> <columns> <picture folder or 'photos'> name [name ...]
"""
import json, sys
from pathlib import Path
import cv2, numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from reference import DATA, NAME, T, scale
from score import normals, read_mask

J = {}
for l in open(sys.argv[1]):
    j = json.loads(l)
    J[j["name"]] = j
cols, src, tiles = int(sys.argv[3]), sys.argv[4], []
for n in sys.argv[5:]:
    j = J[n]
    f = DATA / "files" / f"{n}.jpg" if src == "photos" else next(Path(src).glob(n + ".*g"))
    im = cv2.imread(str(f))
    h, w = im.shape[:2]
    lw = max(1, round(w / 700))
    if j.get("edge"):
        e, b, s = np.array(j["edge"]), np.array(j["border"]), np.array(j["seen"], bool)
        I = lambda p: np.int32(np.round(np.clip(p, -1e4, 2e4) * 8))
        cv2.polylines(im, [I(e)], False, (0, 220, 255), lw, cv2.LINE_AA, 3)
        for i in range(len(b) - 1):
            cv2.line(im, tuple(I(b[i]).tolist()), tuple(I(b[i + 1]).tolist()), (0, 220, 255) if s[i] and s[i + 1] else (0, 0, 255), lw, cv2.LINE_AA, 3)
        if src == "photos":
            m = NAME.fullmatch(n + ".jpg")
            nn = normals(e, b)
            px = scale(m[1], m[4])
            M, v = read_mask(cv2.imread(str(DATA / "files" / f"{n}_mask.png"), 0), e, nn, px)
            y, ok, _ = T.from_mask(M, v)
            q = e + (y * 2 * px)[:, None] * nn
            for i in np.flatnonzero(ok[:-1] & ok[1:]):
                cv2.line(im, tuple(I(q[i]).tolist()), tuple(I(q[i + 1]).tolist()), (255, 255, 0), lw, cv2.LINE_AA, 3)
            c = e[len(e) // 2]                                   # close view around the edge
            x0, y0 = int(np.clip(c[0] - 600, 0, max(0, w - 1200))), int(np.clip(c[1] - 450, 0, max(0, h - 900)))
            im = im[y0:y0 + 900, x0:x0 + 1200]
    k = min(720 / im.shape[1], 540 / im.shape[0])
    t = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    p = np.zeros((560, 720, 3), np.uint8)
    p[:t.shape[0], :t.shape[1]] = t
    cv2.putText(p, f"{n} {j.get('status')} {','.join(j.get('reasons') or [])}", (4, 554), 0, .5, (255, 255, 255), 1, cv2.LINE_AA)
    tiles.append(p)
while len(tiles) % cols:
    tiles.append(tiles[0] * 0)
cv2.imwrite(sys.argv[2], np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
