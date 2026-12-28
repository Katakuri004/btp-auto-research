"""Fetch only the flank photographs and flank masks of ExtraDrey v1.0.

The archives total 194 GB, mostly sensor files. Photographs and masks are the last
members of each TAR, so each archive is read backwards in 4 MB HTTP ranges until a
block holds no photograph or mask header. Only FF/FFL photographs and masks are kept.
Source: https://doi.org/10.15480/882.17237 (public domain mark).
Usage: python hidden_boundary/fetch.py [--workers 12] [--limit SECONDS] [--only CT002_2 ...]
Resumable per archive: finished archives are recorded in index/<archive>.json.
"""
import argparse, concurrent.futures as cf, hashlib, http.client, json, re, time
from pathlib import Path

HOST = "tore.tuhh.de"
API = "/dspace-cris-server/api/core"
BUNDLE = "efee8415-a8eb-4f83-8a13-6fe510ca9097"
ROOT = Path(__file__).resolve().parents[1] / "data/public/extradrey-flank"
BLOCK = 4 * 1024 * 1024
WANT = re.compile(r"_(FF|FFL)(_mask)?\.(jpg|png)$")


class Client:
    def __init__(self):
        self.c = None

    def get(self, path, rng=None, tries=10):
        for k in range(tries):
            try:
                if self.c is None:
                    self.c = http.client.HTTPSConnection(HOST, timeout=60)
                self.c.request("GET", path, headers={"Range": f"bytes={rng[0]}-{rng[1]}"} if rng else {})
                r = self.c.getresponse()
                if rng and r.status != 206:
                    raise OSError(f"status {r.status}")
                if not rng and r.status != 200:
                    raise OSError(f"status {r.status}")
                return r.read()
            except (OSError, http.client.HTTPException):
                self.c = None
                if k == tries - 1:
                    raise
                time.sleep(min(30, 3 * (k + 1)))


def catalogue():
    c, out, page = Client(), [], 0
    while True:
        r = json.loads(c.get(f"{API}/bundles/{BUNDLE}/bitstreams?size=100&page={page}"))
        out += [(b["name"], b["uuid"], b["sizeBytes"], b.get("checkSum", {}).get("value"))
                for b in r["_embedded"]["bitstreams"] if b["name"].endswith(".tar")]
        page += 1
        if page >= r["page"]["totalPages"]:
            return sorted(out, key=lambda b: b[2])


def headers(buf, base):
    """Yield (member path, data offset in buf, size) for every TAR header in buf."""
    for i in range((-base) % 512, len(buf) - 511, 512):
        h = buf[i:i + 512]
        if h[257:262] == b"ustar" and int(h[148:156].strip(b" \0") or b"0", 8) == sum(h) - sum(h[148:156]) + 256:
            s = h[124:136]
            n = int.from_bytes(s[1:], "big") if s[0] & 0x80 else int(s.strip(b" \0") or b"0", 8)
            yield h[:100].split(b"\0")[0].decode(), i + 512, n


def archive(b, stop):
    name, uuid, size, md5 = b
    done = ROOT / "index" / (name + ".json")
    if done.exists():
        return name, "cached", len(json.loads(done.read_text())["files"])
    c, url = Client(), f"{API}/bitstreams/{uuid}/content"
    lo, buf = size, b""
    while lo > 0:
        if time.time() > stop:
            return name, "paused", 0
        new = max(0, lo - BLOCK)
        part = ROOT / "part" / f"{name}-{new}-{lo}.bin"     # finished blocks survive a restart
        chunk = part.read_bytes() if part.exists() else c.get(url, (new, lo - 1))
        if not part.exists() and len(chunk) == lo - new:
            part.write_bytes(chunk)
        if len(chunk) != lo - new:
            raise OSError("short read")
        lo, buf = new, chunk + buf
        if size - lo > BLOCK and not any("/Images/Image/" in p or "/Images/Mask/" in p for p, _, _ in headers(chunk, lo)):
            break
    files, seen = [], []
    for path, i, n in headers(buf, lo):
        seen.append(path)
        if WANT.search(path) and n:
            data = buf[i:i + n]
            f = ROOT / "files" / Path(path).name
            f.write_bytes(data)
            files.append({"name": f.name, "bytes": n, "sha256": hashlib.sha256(data).hexdigest()})
    done.write_text(json.dumps({"archive": name, "archive_md5": md5, "archive_bytes": size,
                                "bytes_read": size - lo, "members_seen": seen, "files": files}))
    for part in (ROOT / "part").glob(f"{name}-*.bin"):
        part.unlink()
    return name, "done", len(files)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--workers", type=int, default=12)
    a.add_argument("--only", nargs="*", help="archive names without .tar")
    a.add_argument("--limit", type=float, default=3600)
    a = a.parse_args()
    for d in ("files", "index", "part"):
        (ROOT / d).mkdir(parents=True, exist_ok=True)
    t = time.time()
    cat = [b for b in catalogue() if not a.only or b[0][:-4] in a.only]
    with cf.ThreadPoolExecutor(a.workers) as ex:
        fut = [ex.submit(archive, b, t + a.limit) for b in cat]
        for i, f in enumerate(cf.as_completed(fut), 1):
            try:
                print(i, len(cat), *f.result(), f"{time.time() - t:.0f}s", flush=True)
            except Exception as e:
                print(i, "ERROR", repr(e)[:160], flush=True)
