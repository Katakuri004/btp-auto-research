"""Run the page's JavaScript engine on pictures, in Node. Python only decodes the pictures and passes the pixels on.

Usage: .venv/Scripts/python wear_outline_app/tests/run_engine.py <out.jsonl> photos|<folder with list.json> [workers]
"""
import json, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import Queue
import cv2

HERE = Path(__file__).resolve().parent


class Child:
    def __init__(self):
        self.p = subprocess.Popen(["node", str(HERE / "engine_child.js")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

    def run(self, name, img, **options):
        h, w = img.shape[:2]
        head = json.dumps({"name": name, "width": w, "height": h, "options": options}).encode()
        try:
            self.p.stdin.write(struct.pack("<I", len(head)) + head + cv2.cvtColor(img, cv2.COLOR_BGR2RGBA).tobytes())
            self.p.stdin.flush()
        except OSError:
            pass
        line = self.p.stdout.readline()
        if not line:                                    # the process died, for example out of memory
            self.__init__()
            return {"name": name, "error": "engine process ended"}
        return json.loads(line)


def jobs(kind):
    if kind == "photos":
        sys.path.insert(0, str(HERE))
        from reference import DATA, INSERTS, NAME, scale
        for f in sorted((DATA / "files").glob("*.jpg")):
            m = NAME.fullmatch(f.name)
            if m and m[1] in INSERTS:
                yield f.stem, f, {"pxPerUm": scale(m[1], m[4])}
    else:
        for e in json.load(open(Path(kind) / "list.json")):
            yield e["file"].rsplit(".", 1)[0], Path(kind) / e["file"], {"pxPerUm": e["pxPerUm"]}


if __name__ == "__main__":
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    pool = Queue()
    for _ in range(n):
        pool.put(Child())

    def one(j):
        c = pool.get()
        try:
            return c.run(j[0], cv2.imread(str(j[1])), **j[2])
        finally:
            pool.put(c)

    with ThreadPoolExecutor(n) as ex, open(sys.argv[1], "w") as f:
        for r in ex.map(one, jobs(sys.argv[2])):
            f.write(json.dumps(r) + "\n")
    while not pool.empty():
        pool.get().p.kill()
