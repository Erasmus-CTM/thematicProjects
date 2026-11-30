"""Build the complete site into _site/: this website plus the copied courses.

    python website/tools/build.py            # everything
    python website/tools/build.py --main     # only this website (same as: quarto render;
                                      # empties _site/, the copied courses are gone)

Steps:
  0. website/tools/make_overviews.py         generated pages and includes (index.qmd, _*.md).
     Must run BEFORE quarto: on a fresh checkout quarto looks for the files to render
     and resolves the includes before its own pre-render step.
  1. quarto render                    -> _site/  (overview pages, AAU and DTU projects)
  2. NTNU/Matematikk3A (own Quarto project, copy of github.com/aacchhee/ingmat3a_ntnu)
                                      -> _site/NTNU/Matematikk3A/
  3. UiO/LinearAlgebraBook (own Quarto project, copy of github.com/Erasmus-CTM/linalg-project),
     student version, HTML only:
        projects                      -> _site/UiO/LinearAlgebraBook/projects/
        book                          -> _site/UiO/LinearAlgebraBook/book/
  4. Sites that come already built (their docs/ folder is in git), copied unchanged:
        LU/PythonCrashCourse/docs     -> _site/LU/PythonCrashCourse/
        RUBTutorials/<name>/docs      -> _site/RUBTutorials/<name>/

The NTNU course gets the extensions of this repository (_extensions/, CTM Assessment)
copied in before it is rendered. NTNU and the book run Python while rendering
(jupyter with numpy, scipy, matplotlib, sympy).
"""
import os
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent   # repository root
SITE = ROOT / "_site"


def quarto(*args: str, cwd: pathlib.Path) -> None:
    print(f"\n> quarto {' '.join(args)}   (in {cwd.relative_to(ROOT).as_posix() or '.'})", flush=True)
    subprocess.run(["quarto", *args], cwd=cwd, check=True)


def rel(target: pathlib.Path, start: pathlib.Path) -> str:
    return pathlib.Path(os.path.relpath(target, start)).as_posix()


def main() -> int:
    subprocess.run([sys.executable, str(ROOT / "website" / "tools" / "make_overviews.py")], cwd=ROOT, check=True)
    quarto("render", cwd=ROOT)
    if "--main" in sys.argv:
        return 0

    ntnu = ROOT / "NTNU" / "Matematikk3A"
    for ext in (ROOT / "_extensions").iterdir():
        dst = ntnu / "_extensions" / ext.name
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(ext, dst)
    quarto("render", "--output-dir", rel(SITE / "NTNU" / "Matematikk3A", ntnu), cwd=ntnu)

    book = ROOT / "UiO" / "LinearAlgebraBook"
    for part in ("projects", "book"):
        quarto("render", "--profile", f"{part},student", "--to", "html",
               "--output-dir", rel(SITE / "UiO" / "LinearAlgebraBook" / part, book), cwd=book)

    # sites that come already built (their docs/ folder is in git): copied unchanged
    prebuilt = [(ROOT / "LU" / "PythonCrashCourse" / "docs", SITE / "LU" / "PythonCrashCourse")]
    prebuilt += [(d / "docs", SITE / "RUBTutorials" / d.name)
                 for d in sorted((ROOT / "RUBTutorials").iterdir()) if (d / "docs").is_dir()]
    for src, dst in prebuilt:
        print(f"\n> copy {src.relative_to(ROOT).as_posix()} -> {dst.relative_to(ROOT).as_posix()}")
        shutil.copytree(src, dst, dirs_exist_ok=True)

    print(f"\nDone: {SITE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
