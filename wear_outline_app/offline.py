"""Pack the page and everything it loads into one HTML file that opens with a double click, without internet.

Usage: python wear_outline_app/offline.py output/flank-wear-outline.html
The page's own scripts and style are inlined. All other files go into window.WEAR_ASSETS as Blobs, by relative path.
"""
import base64, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKIP = {"offline.py", "index.html"}
TYPES = {".js": "text/javascript", ".mjs": "text/javascript", ".wasm": "application/wasm", ".json": "application/json",
         ".jpg": "image/jpeg", ".png": "image/png", ".woff2": "font/woff2"}


def main(out):
    html = (HERE / "index.html").read_text(encoding="utf-8")
    inlined = set()

    def script(m):
        inlined.add(m[1])
        return "<script>\n" + (HERE / m[1]).read_text(encoding="utf-8").replace("</script", "<\\/script") + "\n</script>"

    def style(m):
        inlined.add(m[1])
        return "<style>\n" + (HERE / m[1]).read_text(encoding="utf-8") + "\n</style>"

    html = re.sub(r'<script src="([^":]+)"[^>]*></script>', script, html)
    html = re.sub(r'<link rel="stylesheet" href="([^":]+)"[^>]*>', style, html)
    left = re.findall(r'(?:src|href)="(?!#|data:|https?:|mailto:)([^"]+)"', html)
    if left:
        sys.exit(f"still loaded by path: {left}")
    data = []
    for f in sorted(HERE.rglob("*")):
        p = f.relative_to(HERE).as_posix()
        if f.is_dir() or p in SKIP or p in inlined or p.startswith("tests/") or f.suffix in (".py", ".md", ".pyc"):
            continue
        # one script element per file keeps every string well under the browsers' length limits
        data.append(f'<script type="text/plain" data-asset="{p}" data-type="{TYPES.get(f.suffix, "application/octet-stream")}">'
                    + base64.b64encode(f.read_bytes()).decode() + "</script>")
    unpack = """<script>
window.WEAR_ASSETS = {};
for (const s of document.querySelectorAll('script[data-asset]')) {
  const text = s.textContent, parts = [];
  for (let i = 0; i < text.length; i += 1 << 20) parts.push(Uint8Array.from(atob(text.slice(i, i + (1 << 20))), c => c.charCodeAt(0)));
  window.WEAR_ASSETS[s.dataset.asset] = new Blob(parts, { type: s.dataset.type });
  s.remove();
}
</script>"""
    i = html.index("<script>", html.index("<body"))          # before the page's first own script
    html = html[:i] + "\n".join(data) + "\n" + unpack + "\n" + html[i:]
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(html, encoding="utf-8", newline="\n")
    print(out, round(len(html) / 1e6, 1), "MB,", len(data), "files inside")


if __name__ == "__main__":
    main(sys.argv[1])
