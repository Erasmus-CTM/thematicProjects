# Thematic projects for applied mathematics
This repository contains a collection of project descriptions focused on using mathematical concepts in 'real' applications.

**Website:** <https://erasmus-ctm.github.io/thematicProjects/> – all projects of the Erasmus+ project CTM, each with an overview page.

## Collections

| Folder | Collection |
|---|---|
| `Calculus/`, `LinearAlgebra/` | Thematic projects from Aalborg University (AAU), sorted by subject and topic |
| `DTU/SmallProjects/`, `DTU/LargeProjects/` | Projects from the Technical University of Denmark, imported from the former CTM site at DTU |
| `NTNU/` | The course *Matematikk 3A* (NTNU) with its weekly projects; `NTNU/Matematikk3A/` is a copy of [aacchhee/ingmat3a_ntnu](https://github.com/aacchhee/ingmat3a_ntnu) |
| `LU/` | The *Python Crash Course* (Lund University); `LU/PythonCrashCourse/` is a copy of [Erasmus-CTM/crashcourse_python](https://github.com/Erasmus-CTM/crashcourse_python) |
| `RUB/` | Overview pages of the RUB tutorials, which are in `RUBTutorials/` |
| `website/` | The website itself: one page per university, the list of all projects, theme, styles and build scripts (`tools/`). The start page is `index.qmd`, the configuration `_quarto.yml`. |
| `UiO/` | The book *Linear algebra and numerical methods* (UiO) with its projects; `UiO/LinearAlgebraBook/` is a copy of [Erasmus-CTM/linalg-project](https://github.com/Erasmus-CTM/linalg-project) |

## Add a project

A project is a folder with its material and a `README.md` that starts with a title and a bullet list:

```markdown
# Road planning

* **Workload:** 4-6 hours
* **Study programme:** Civil engineering; Land surveying
* **Prerequisites:** Planar curves; curvature
* **Languages:** Danish
* **University:** AAU
* **Authors:** Jane Doe; John Doe
```

When the site is built, `website/tools/make_overviews.py` turns the README into the project's overview page (all fields are described there).

## Building the website

Quarto 1.8.27 or newer and Python 3. `quarto preview` shows the website while you write. `python website/tools/build.py` builds everything, including the NTNU course and the book (they need Python with numpy, scipy, matplotlib, pandas, sympy and jupyter). On every push to `main`, the workflow in `.github/workflows/publish.yml` builds the site and publishes it on GitHub Pages.

## RUB Tutorials
The folder [RUBTutorials](RUBTutorials/) holds four interactive Quarto tutorials from Ruhr-Universität Bochum: curve sketching, matrices, statistics and a guide to building such material with Quarto.

## License
All projects are published under the [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.en) license.
