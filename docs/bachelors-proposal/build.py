"""Portable, out-of-tree build of the two-column undergraduate proposal."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile
import argparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
JOB = "CNC-TURNING-PROPOSAL"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="PDF and optional source ZIP directory")
    parser.add_argument("--zip", action="store_true", help="Also make a portable LaTeX source bundle")
    args = parser.parse_args()
    shared = ROOT / "refs" / "library.bib"
    bib = HERE / "library.bib" if (HERE / "library.bib").is_file() else shared
    if not bib.is_file():
        raise SystemExit("Need library.bib from the bundle or refs/library.bib from the repository.")
    folder = args.output or (HERE / "build" if bib.parent == HERE else ROOT / "output" / "pdf")
    folder.mkdir(parents=True, exist_ok=True)
    paths = [*HERE.glob("*.tex"), *HERE.glob("sections/*.tex"), *HERE.glob("figures/*.tex"), HERE / "figures/fig005.png", HERE / "figures/fig007.png",
             HERE / "build.py", HERE / "README.md"]
    with tempfile.TemporaryDirectory(prefix="turning-tex-") as tmp:
        workspace = Path(tmp)
        for p in paths:
            if p.is_file():
                local = workspace / p.relative_to(HERE)
                local.parent.mkdir(exist_ok=True)
                shutil.copyfile(p, local)
        shutil.copyfile(bib, workspace / "library.bib")
        if args.zip:
            with zipfile.ZipFile(folder / (JOB + "-SOURCE.zip"), "w", zipfile.ZIP_DEFLATED) as bundle:
                for p in sorted(workspace.rglob("*")):
                    if p.is_file():
                        bundle.write(p, p.relative_to(workspace).as_posix())
        latex = ["pdflatex", "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", "main.tex"]
        for cmd in [latex, ["bibtex", "main"], latex, latex]:
            run = subprocess.run(cmd, cwd=workspace, capture_output=True)
            if run.returncode:
                raise SystemExit((run.stdout + run.stderr).decode(errors="replace")[-2200:])
        log = (workspace / "main.log").read_text(errors="replace")
        lines = log.splitlines()
        for i, line in enumerate(lines):
            if "Overfull" in line or "Warning:" in line:
                print("\n".join(lines[i:i+3]))
        if any(x in log for x in ("undefined references", "undefined citations", "multiply defined",
                                  "Overfull \\hbox", "Overfull \\vbox", "Rerun to get cross-references right")):
            raise SystemExit("Check overflow and cross-references before distributing the PDF.")
        shutil.copyfile(workspace / "main.pdf", folder / (JOB + ".pdf"))
        print(folder / (JOB + ".pdf"))


if __name__ == "__main__":
    main()
