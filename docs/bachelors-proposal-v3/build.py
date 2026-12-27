"""Portable out-of-tree LaTeX builder for the V3 Bachelor's research proposal."""
from pathlib import Path
import argparse
import shutil
import subprocess
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
JOB = "CNC-TURNING-PROPOSAL-V3"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE, help="Destination directory for PDF/ZIP")
    parser.add_argument("--zip", action="store_true", help="Also build a portable LaTeX source ZIP")
    args = parser.parse_args()

    if shutil.which("pdflatex") is None or shutil.which("biber") is None:
        raise SystemExit(
            "pdflatex and/or biber are not installed in this environment.\n"
            "Use `python build_html_pdf.py` to render the publication-grade PDF via headless Chrome, "
            "or compile main.tex on a TeX Live / MiKTeX installation."
        )

    args.output.mkdir(parents=True, exist_ok=True)
    sections = sorted((HERE / "sections").glob("*.tex"))
    figs = [p for p in (HERE / "figures").iterdir() if p.suffix.lower() in {".png", ".jpg", ".pdf"}]
    paths = [*HERE.glob("*.tex"), HERE / "refs_v3.bib", HERE / "build.py", HERE / "README.md", *sections, *figs]

    with tempfile.TemporaryDirectory(prefix="turning-v3-tex-") as tmp:
        ws = Path(tmp)
        for p in paths:
            dst = ws / p.relative_to(HERE)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, dst)

        latex = ["pdflatex", "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", "main.tex"]
        for cmd in [latex, ["biber", "main"], latex, latex]:
            proc = subprocess.run(cmd, cwd=ws, capture_output=True)
            if proc.returncode:
                raise SystemExit((proc.stdout + proc.stderr).decode(errors="replace")[-3500:])

        log = (ws / "main.log").read_text(errors="replace")
        for marker in ("undefined references", "undefined citations", "multiply defined"):
            if marker in log:
                raise SystemExit(f"LaTeX check failed: detected '{marker}' in main.log")

        out_pdf = args.output / f"{JOB}.pdf"
        shutil.copyfile(ws / "main.pdf", out_pdf)
        if args.zip:
            out_zip = args.output / f"{JOB}-SOURCE.zip"
            with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zf:
                for p in sorted(paths):
                    zf.write(ws / p.relative_to(HERE), p.relative_to(HERE).as_posix())
            print(out_zip)
        print(out_pdf)


if __name__ == "__main__":
    main()
