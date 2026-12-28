"""Compile and package the editable chapter-based proposal with pdfLaTeX and Biber."""
import argparse
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
JOB = "CNC-TURNING-PROPOSAL-V7"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "build")
    parser.add_argument("--zip", action="store_true")
    parser.add_argument("--proof", type=Path, help="Keep the final compiler logs here")
    args = parser.parse_args()
    files = [ROOT / "README.md", ROOT / "build.py", ROOT / "sources.bib", *ROOT.glob("*.tex")]
    for folder, types in [("chapters", [".tex"]), ("front", [".tex"]),
                          ("figures", [".jpg", ".pdf"]), ("replication", [".py", ".json", ".md", ".csv"])]:
        files.extend(p for p in (ROOT / folder).glob("*") if p.suffix in types)
    with tempfile.TemporaryDirectory(prefix="turning-preprint-") as tmp:
        ws = Path(tmp)
        for src in files:
            dest = ws / src.relative_to(ROOT)
            dest.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(src, dest)
        latex = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-no-shell-escape", "main.tex"]
        for command in (latex, ["biber", "main"], latex, latex, latex):
            process = subprocess.run(command, cwd=ws, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if process.returncode:
                raise SystemExit(process.stdout.decode(errors="replace")[-1600:])
        if args.proof:
            args.proof.mkdir(parents=True, exist_ok=True)
            for filename in ("main.log", "main.blg", "main.bbl", "main.aux", "main.toc", "main.lot", "main.lof"):
                shutil.copyfile(ws / filename, args.proof / filename)
        log = (ws / "main.log").read_text(errors="replace")
        for line in log.splitlines():
            if any(marker in line for marker in ("Overfull", "Warning:", "Missing character:")):
                print(line)
        if any(x in log for x in ("undefined references", "undefined citations", "multiply defined")):
            raise SystemExit("Unresolved references in final LaTeX pass")
        args.output.mkdir(parents=True, exist_ok=True)
        pdf = args.output / (JOB + ".pdf")
        shutil.copyfile(ws / "main.pdf", pdf)
        print(pdf)
        if args.zip:
            bundle = args.output / (JOB + "-SOURCE.zip")
            with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as z:
                for path in sorted(files):
                    z.write(path, path.relative_to(ROOT).as_posix())
            print(bundle)


if __name__ == "__main__":
    main()
