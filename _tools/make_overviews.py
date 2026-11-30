"""Write the overview page (index.qmd) of every project from its README.md.

Runs automatically before each render (pre-render in _quarto.yml). Can also be run
by hand from the repository root:  python _tools/make_overviews.py

A project is a folder with a README.md like this:

    # Road planning

    * **Workload:** 4-6 hours
    * **Study programme:** Civil engineering; Land surveying
    * **Prerequisites:** Planar curves; curvature
    * **Languages:** Danish

    Optional free text: what the project is about. Shown on the overview page.

Optional fields: University, Authors, Subject, Topic, Python packages,
Learning objectives, Licence, Pages, Source. Without "Subject"/"Topic" they come from the
path (Calculus/Curves/RoadPlanning -> Calculus, Curves).

"Pages" lists the material in reading order, separated by ";": file names in the
folder (theory.ipynb; project.ipynb) or Markdown links ([Week 5](../../x.html)).
Without it, every .qmd and .ipynb file in the folder is listed. Each page becomes a
button on the overview page. "Source" is the folder with the files (path in the
repository, or a URL) when they are not in the project folder itself.

The generated index.qmd files are not in git (.gitignore). Only standard library.
"""
import json
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = "https://github.com/Erasmus-CTM/thematicProjects"

# glob of project READMEs -> collection defaults
COLLECTIONS = [
    ("Calculus/*/*/README.md",      {"collection": "AAU", "university": "AAU", "licence": "CC BY-NC-SA 4.0"}),
    ("LinearAlgebra/*/*/README.md", {"collection": "AAU", "university": "AAU", "licence": "CC BY-NC-SA 4.0"}),
    ("DTU/*/*/README.md",           {"collection": "DTU", "university": "DTU", "licence": ""}),
    ("NTNU/Projects/*/README.md",   {"collection": "NTNU", "university": "NTNU", "licence": "CC BY-SA 4.0"}),
    ("UiO/Projects/*/README.md",    {"collection": "UiO", "university": "UiO", "licence": "CC BY-NC-SA 4.0"}),
    ("LU/Projects/*/README.md",     {"collection": "LU", "university": "LU", "licence": ""}),
    ("RUB/Projects/*/README.md",    {"collection": "RUB", "university": "RUB", "licence": ""}),
]
SUBJECTS = {"Calculus": "Calculus", "LinearAlgebra": "Linear Algebra"}
LANG = {"DA": "Danish", "EN": "English", "DE": "German", "NO": "Norwegian", "NB": "Norwegian",
        "SV": "Swedish"}
LICENCE_URL = {"CC BY-NC-SA 4.0": "https://creativecommons.org/licenses/by-nc-sa/4.0/deed.en",
               "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/deed.en",
               "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/deed.en"}
# fields shown on the overview page, in this order
UNIVERSITIES = {"AAU": "Aalborg University", "DTU": "Technical University of Denmark",
                "LU": "Lund University", "NTNU": "Norwegian University of Science and Technology",
                "RUB": "Ruhr University Bochum", "UiO": "University of Oslo"}
# Fact box, same order on every page (Licence is added last). Missing fields are left out.
SHOWN = ["Workload", "Languages", "Prerequisites", "Study programme", "Authors", "University"]
# Longer fields: shown below the description, not in the fact box.
DETAILS = ["Learning objectives", "Python packages"]


def split_camel(name: str) -> str:
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", name)


def q(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def parse(text: str):
    title = ""
    m = re.search(r"^#\s+(.+)$", text, re.M)
    if m:
        title = m.group(1).strip()
        text = text[m.end():]
    fields, body = {}, []
    for line in text.splitlines():
        f = re.match(r"^\s*[*-]\s*\*\*([^*:]+):?\*\*:?\s*(.*)$", line)
        if f and not body:
            fields[f.group(1).strip().lower()] = f.group(2).strip()
        elif line.strip() or body:
            body.append(line)
    return title, fields, "\n".join(body).strip()


def page_title(path: pathlib.Path) -> str:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return path.stem
    if path.suffix == ".ipynb":
        try:
            cells = json.loads(text)["cells"]
            text = "".join(cells[0]["source"]) if cells else ""
        except (ValueError, KeyError):
            return path.stem
    m = re.search(r'^title:\s*["\']?(.+?)["\']?\s*$', text, re.M)
    return m.group(1) if m else path.stem


def pages(folder: pathlib.Path, spec: str):
    """[(label, href, is_notebook)] in reading order."""
    out = []
    if spec:
        for item in [s.strip() for s in spec.split(";") if s.strip()]:
            link = re.match(r"^\[(.+)\]\((.+)\)$", item)
            if link:
                out.append((link.group(1), link.group(2), link.group(2).endswith(".ipynb")))
            else:
                out.append((page_title(folder / item), item, item.endswith(".ipynb")))
        return out
    files = sorted(p for p in folder.iterdir()
                   if p.suffix in (".qmd", ".ipynb") and p.name != "index.qmd")
    for p in files:
        label = page_title(p)
        m = re.search(r"([A-Z]{2})$", p.stem)
        if m and m.group(1) in LANG:
            label += f" ({LANG[m.group(1)]})"
        out.append((label, p.name, p.suffix == ".ipynb"))
    return out


def short_workload(text: str) -> str:
    """'20-50 hours (including typesetting ...)' -> '20-50 hours' for the tables."""
    return re.sub(r"\s*\(.*\)\s*$", "", text).split(",")[0].strip()


def overview(readme: pathlib.Path, defaults: dict) -> tuple[pathlib.Path, str, dict]:
    folder = readme.parent
    rel = folder.relative_to(ROOT).as_posix()
    title, f, body = parse(readme.read_text(encoding="utf-8"))
    parts = rel.split("/")
    subject = f.get("subject") or SUBJECTS.get(parts[0], "")
    topic = f.get("topic") or (split_camel(parts[1]) if parts[0] in SUBJECTS else "")
    material = pages(folder, f.get("pages", ""))
    langs = f.get("languages") or ", ".join(
        sorted({LANG[m.group(1)] for p in folder.glob("*.qmd")
                for m in [re.search(r"([A-Z]{2})$", p.stem)] if m and m.group(1) in LANG}))
    f["languages"] = langs
    f.setdefault("university", defaults["university"])
    licence = f.get("licence", defaults["licence"])
    title = title or split_camel(folder.name)

    meta = {
        "title": title,
        "subtitle": " · ".join(x for x in (subject, topic) if x),
        "subject": subject, "topic": topic,
        "workload": f.get("workload", ""), "languages": langs.replace(";", ","),
        "university": f["university"], "collection": defaults["collection"],
    }
    lines = ["---"]
    lines += [f"{k}: {q(v)}" if isinstance(v, str) else f"{k}: [{', '.join(q(x) for x in v)}]"
              for k, v in meta.items()]
    lines += ["toc: false",
              "# GENERATED from README.md by _tools/make_overviews.py - edit the README instead.",
              "---", ""]
    uni = defaults["university"]
    back = pathlib.Path(os.path.relpath(ROOT / defaults["collection"] / "index.qmd", folder)).as_posix()
    lines += [f"[← {UNIVERSITIES.get(uni, uni)}]({back}){{.ctm-back}}", ""]
    facts = [(k, UNIVERSITIES.get(f[k.lower()], f[k.lower()]) if k == "University" else f[k.lower()])
             for k in SHOWN if f.get(k.lower())]
    if facts:
        lines += ["::: {.ctm-facts}"]
        lines += [f"- **{k}:** {v}" for k, v in facts]
        if licence:
            url = LICENCE_URL.get(licence)
            lines.append(f"- **Licence:** [{licence}]({url})" if url else f"- **Licence:** {licence}")
        lines += [":::", ""]
    if body:
        lines += [body, ""]
    details = [(k, f[k.lower()]) for k in DETAILS if f.get(k.lower())]
    if details:
        lines += ["::: {.ctm-details}"]
        for k, v in details:
            lines += [f"**{k}:** {v}", ""]
        lines += [":::", ""]
    if material:
        # one button per page in reading order; notebooks also as download
        lines += ["## Material", ""]
        for i, (label, href, nb) in enumerate(material):
            style = ".btn .btn-primary" if i == 0 else ".btn .btn-outline-primary"
            lines.append(f"[{label}]({href}){{{style} .ctm-material}}")
        downloads = [(label, href) for label, href, nb in material if nb]
        if downloads:
            lines += ["", "Notebooks to download and run in Jupyter: " + ", ".join(
                f"[{label}]({REPO}/blob/main/{rel}/{href})" for label, href in downloads) + "."]
        lines.append("")
    # "Source:" in the README = folder of the files (relative to the repository) or a URL
    source = f.get("source", "")
    if source.startswith("http"):
        lines += [f"[Source files]({source})", ""]
    else:
        lines += [f"[All files of this project on GitHub]({REPO}/tree/main/{source or rel})", ""]
    record = {"title": title, "subject": subject or "Other", "topic": topic,
              "workload": short_workload(f.get("workload", "")),
              "languages": langs.replace(";", ","), "university": f["university"],
              "page": folder / "index.qmd", "folder": rel, "collection": defaults["collection"]}
    return folder / "index.qmd", "\n".join(lines), record


def write(target: pathlib.Path, text: str) -> bool:
    if target.exists() and target.read_text(encoding="utf-8") == text:
        return False
    target.write_text(text, encoding="utf-8")
    return True


def grouped(records: list, page: pathlib.Path, with_uni: bool = False) -> str:
    """Projects in folded sections (<details>, closed), one per subject, each a plain
    table sorted by topic. Included into `page`, so links are relative to it."""
    out = ["<!-- GENERATED by _tools/make_overviews.py -->", ""]
    # courses (NTNU weeks, book chapters) keep their own order, the rest goes by topic
    order = lambda r: (r["folder"],) if r["collection"] in ("NTNU", "UiO") else (r["topic"], r["title"])
    subjects = sorted({r["subject"] for r in records})
    if len(records) <= 6 or len(subjects) == 1:
        # few projects or one subject: a single plain table, no folds
        head = ["Project", "Subject", "Topic", "Workload", "Language"]
        out += ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
        for r in sorted(records, key=order):
            link = pathlib.Path(os.path.relpath(r["page"], page.parent)).as_posix()
            cells = [f"[{r['title']}]({link})", r["subject"], r["topic"], r["workload"], r["languages"]]
            out.append("| " + " | ".join(c.replace("|", "/") for c in cells) + " |")
        out += ["", ": {.ctm-projects}", ""]
        return "\n".join(drop_empty_columns(out))
    for s in subjects:
        rows = sorted((r for r in records if r["subject"] == s), key=order)
        n = len(rows)
        out += ['<details class="ctm-fold">',
                f'<summary>{s} <span class="ctm-count">{n} {"project" if n == 1 else "projects"}</span></summary>',
                ""]
        head = ["Project", "Topic", "Workload", "Language"] + (["From"] if with_uni else [])
        out += ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
        for r in rows:
            link = pathlib.Path(os.path.relpath(r["page"], page.parent)).as_posix()
            cells = [f"[{r['title']}]({link})", r["topic"], r["workload"], r["languages"]]
            if with_uni:
                cells.append(r["university"])
            out.append("| " + " | ".join(c.replace("|", "/") for c in cells) + " |")
        out += ["", ": {.ctm-projects}", "", "</details>", ""]
    return "\n".join(drop_empty_columns(out))


def drop_empty_columns(lines: list) -> list:
    """Remove table columns that are empty in every row (e.g. no workload known)."""
    out, i = [], 0
    while i < len(lines):
        if not lines[i].startswith("| "):
            out.append(lines[i])
            i += 1
            continue
        j = i
        while j < len(lines) and lines[j].startswith("|"):
            j += 1
        rows = [[c.strip() for c in l.strip()[1:-1].split("|")] for l in lines[i:j]]
        head, body = rows[0], rows[2:]
        keep = [k for k in range(len(head)) if any(r[k] for r in body)]
        out.append("| " + " | ".join(head[k] for k in keep) + " |")
        out.append("|" + "---|" * len(keep))
        out += ["| " + " | ".join(r[k] for k in keep) + " |" for r in body]
        i = j
    return out


def main() -> int:
    n = changed = 0
    records = []
    for pattern, defaults in COLLECTIONS:
        for readme in sorted(ROOT.glob(pattern)):
            target, text, record = overview(readme, defaults)
            records.append(record)
            n += 1
            changed += write(target, text)
    # folded project lists, included by the university pages and by all.qmd
    groups = {f"{c}/_projects.md": [r for r in records if r["collection"] == c]
              for c in ("AAU", "NTNU", "UiO", "LU", "RUB")}
    groups["DTU/_small.md"] = [r for r in records if r["folder"].startswith("DTU/SmallProjects/")]
    groups["DTU/_large.md"] = [r for r in records if r["folder"].startswith("DTU/LargeProjects/")]
    for name, recs in groups.items():
        target = ROOT / name
        changed += write(target, grouped(recs, target.parent / "index.qmd"))
    changed += write(ROOT / "_all-projects.md", grouped(records, ROOT / "all.qmd", with_uni=True))
    print(f"make_overviews: {n} projects, {changed} files updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
