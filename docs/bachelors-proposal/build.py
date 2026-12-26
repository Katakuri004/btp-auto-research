"""Portable, out-of-tree build of the Bachelor's project proposal PDF."""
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
    active_sections = [
        "00-front.tex", "01-background.tex", "02-literature.tex", "03-synthesis.tex",
        "05-methods.tex", "06-results.tex", "07-conclusions.tex", "08-appendix.tex",
        "10-bibliography.tex",
    ]
    paths = [
        *HERE.glob("*.tex"),
        *[HERE / "sections" / s for s in active_sections],
        HERE / "figures" / "fig007.png",
        HERE / "figures" / "edge_schematic.tex",
        HERE / "figures" / "workflow_tikz.tex",
        HERE / "figures" / "inspection.mmd",
        HERE / "build.py",
        HERE / "README.md",
    ]
    with tempfile.TemporaryDirectory(prefix="turning-tex-") as tmp:
        workspace = Path(tmp)
        for p in paths:
            local = workspace / p.relative_to(HERE)
            local.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, local)
        shutil.copyfile(bib, workspace / "library.bib")
        latex = ["pdflatex", "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", "main.tex"]
        for cmd in [latex, ["biber", "main"], latex, latex, latex]:
            run = subprocess.run(cmd, cwd=workspace, capture_output=True)
            if run.returncode:
                raise SystemExit((run.stdout + run.stderr).decode(errors="replace")[-3000:])
        log = (workspace / "main.log").read_text(errors="replace")
        blg = (workspace / "main.blg").read_text(errors="replace")
        if "WARN -" in blg or "ERROR -" in blg:
            raise SystemExit("\n".join(line for line in blg.splitlines() if "WARN -" in line or "ERROR -" in line))
        lines = log.splitlines()
        for i, line in enumerate(lines):
            if "Overfull" in line or "Warning:" in line:
                print("\n".join(lines[i:i+3]))
        if any(x in log for x in ("undefined references", "undefined citations", "multiply defined",
                                  "Overfull \\hbox", "Overfull \\vbox", "Rerun to get cross-references right", "Please (re)run Biber")):
            raise SystemExit("Check overflow and cross-references before distributing the PDF.")
        shutil.copyfile(workspace / "main.pdf", folder / (JOB + ".pdf"))
        if args.zip:
            with zipfile.ZipFile(folder / (JOB + "-SOURCE.zip"), "w", zipfile.ZIP_DEFLATED) as bundle:
                members = [p.relative_to(HERE) for p in paths] + [Path("library.bib")]
                for member in sorted(members):
                    bundle.write(workspace / member, member.as_posix())
        print(folder / (JOB + ".pdf"))


if __name__ == "__main__":
    main()
