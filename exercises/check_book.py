#!/usr/bin/env python3
"""Check the whole book: structure, links, student archive, fresh-kernel runs and a clean build.

Run me when: you change a notebook, _toc.yml, _config.yml, a course lab or the student archive.

    python3 exercises/check_book.py                # all checks
    python3 exercises/check_book.py --static       # skip the notebook runs and the book build
    python3 exercises/check_book.py --rebuild-zip  # make Course/Lab-Files-For-Students.zip again

The checks:

1. _toc.yml lists the 15 numbered notebooks in the book order (Dates before Email), and the
   build config stops on a cell error and always executes.
2. Each notebook has a chapter title (compared with the baseline snapshot in exercises/baseline/).
3. Local links and images in notebooks and in the reader documents exist.
4. Each student lab has a solution, and the student archive has the same files and bytes as
   Course/Lab-Files-For-Students/ (and no solution file).
5. The setup scripts that the labs need can be resolved from the repository root.
6. Every notebook and course section runs from a fresh kernel (exercises/run.py --all).
7. The book builds in a clean temporary tree with saved outputs and caches cleared.
   Nothing generated is written inside the repository.

The exit code is 0 when all checks pass and 1 when one fails.
"""
import argparse
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import baseline

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

ZIP_PATH = os.path.join(REPO, "Course", "Lab-Files-For-Students.zip")
STUDENT_DIR = os.path.join(REPO, "Course", "Lab-Files-For-Students")
SOLUTION_DIR = os.path.join(REPO, "Course", "Lab-Solutions")
ZIP_ROOT_PATH = "Course/Lab-Files-For-Students"  # where the lab files sit in the archive

# The reading order in _toc.yml. Dates (07) comes before Email (05).
TOC_ORDER = [
    "00-Preface", "01-A-SELECT-Review", "02-Function-Junction",
    "03-Names-Names-Names", "04-Location-Location-Location", "07-Dates-Dates-Dates",
    "05-Email", "06-Phone-Numbers", "08-Bad-Characters", "09-Orthogonal-Data",
    "10-The-Big-Score", "11-Data-Quality-Or-GIGO", "12-Tying-It-All-Together",
    "13-Code-Is-Data-Too", "14-Data-Model",
]
# A solution file without a student file: the lesson itself is the exercise.
SOLUTION_ONLY = {"13a-Lab-Data-Quality.sql"}
DOCS = ["README.md", "index.md", "Course/README.md", "Setup/README.md", "exercises/README.md", "data/README.md"]


# ---------------------------------------------------------------- helpers

def path(*parts):
    return os.path.join(REPO, *parts)


def read(*parts):
    with open(path(*parts), encoding="utf-8") as f:
        return f.read()


def notebook_cells(name):
    with open(path(name + ".ipynb"), encoding="utf-8") as f:
        return json.load(f)["cells"]


def source(cell):
    s = cell.get("source", "")
    return "".join(s) if isinstance(s, list) else s


def first_heading(cells):
    for cell in cells:
        if cell["cell_type"] != "markdown":
            continue
        for line in source(cell).splitlines():
            m = re.match(r"#\s+(.+)", line)
            if m:
                return m.group(1).strip()
    return None


# ---------------------------------------------------------------- checks (each returns problems)

def check_toc_config():
    problems = []
    toc = read("_toc.yml")
    files = re.findall(r"^\s*-\s*file:\s*(\S+)", toc, re.M)
    if files[0] != "00-Preface":
        problems.append(f"_toc.yml: expected 00-Preface first, found {files[0]}")
    if files != TOC_ORDER:
        problems.append(f"_toc.yml: chapter order differs.\n  expected {TOC_ORDER}\n  found    {files}")
    for name in TOC_ORDER:
        if not os.path.isfile(path(name + ".ipynb")):
            problems.append(f"missing notebook {name}.ipynb")
    numbered = sorted(f[:-6] for f in os.listdir(REPO) if re.match(r"\d\d-.*\.ipynb$", f))
    if numbered != sorted(TOC_ORDER):
        problems.append(f"numbered notebooks on disk differ from the TOC: {numbered}")
    cfg = read("_config.yml")
    if not re.search(r"^\s*allow_errors\s*:\s*false\b", cfg, re.M):
        problems.append("_config.yml: execute.allow_errors must be false")
    if not re.search(r"^\s*execute_notebooks\s*:\s*force\b", cfg, re.M):
        problems.append("_config.yml: execute.execute_notebooks must be force")
    return problems


def check_titles():
    problems = []
    for name in TOC_ORDER:
        title = first_heading(notebook_cells(name))
        if not title:
            problems.append(f"{name}: no chapter title (a markdown cell with a '# ' heading)")
            continue
        base = first_heading(baseline.notebook(name + ".ipynb")["cells"])
        if base and base != title:
            problems.append(f"{name}: title changed from {base!r} to {title!r}")
    return problems


LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|!\[[^\]]*\]\(([^)\s]+)\)|(?:src|href)=\"([^\"]+)\"")


def local_targets(text):
    for m in LINK.finditer(text):
        target = next(g for g in m.groups() if g)
        if re.match(r"([a-z][a-z0-9+.-]*:|#|\{|/)", target, re.I) or target.startswith("data:"):
            continue
        yield target.split("#")[0].split("?")[0]


def check_links():
    problems = []
    for name in TOC_ORDER:
        for i, cell in enumerate(notebook_cells(name)):
            if cell["cell_type"] != "markdown":
                continue
            for t in local_targets(source(cell)):
                if t and not os.path.exists(path(t)):
                    problems.append(f"{name}.ipynb cell {i}: broken local link {t}")
    for doc in DOCS:
        if not os.path.isfile(path(doc)):
            problems.append(f"missing document {doc}")
            continue
        base = os.path.dirname(path(doc))
        for t in local_targets(read(doc)):
            if t and not os.path.exists(os.path.normpath(os.path.join(base, t.replace("%20", " ")))):
                problems.append(f"{doc}: broken local link {t}")
    return problems


def lab_key(filename):
    """'02a-Lab-...' -> ('02', 'a'); '17d-Lab-...' -> ('17', 'd')."""
    m = re.match(r"(\d\d)([a-z])-", filename)
    return (m.group(1), m.group(2)) if m else None


def check_labs():
    problems = []
    students = sorted(f for f in os.listdir(STUDENT_DIR) if f.endswith(".sql"))
    solutions = sorted(f for f in os.listdir(SOLUTION_DIR) if f.endswith(".sql"))
    sol_by_num = {}
    for f in solutions:
        k = lab_key(f)
        if k:
            sol_by_num.setdefault(k[0], []).append(f)
    for f in students:
        k = lab_key(f)
        if not k:
            continue  # the setup script
        # a student file 'NNa' pairs with 'NNb'; 'NNd' pairs with 'NNe'
        want = chr(ord(k[1]) + 1)
        pair = [s for s in sol_by_num.get(k[0], []) if lab_key(s)[1] == want]
        if not pair:
            problems.append(f"{f}: no paired solution ({k[0]}{want}-...) in Course/Lab-Solutions/")
    for f in solutions:
        k = lab_key(f)
        if k and f not in SOLUTION_ONLY:
            want = chr(ord(k[1]) - 1)
            if not any(lab_key(s) == (k[0], want) for s in students):
                problems.append(f"{f}: no paired student file ({k[0]}{want}-...) in Lab-Files-For-Students/")
    problems += check_zip(students)
    return problems


CANONICAL_CSV = ["course_customers.csv", "course_marketing_list.csv", "customers.csv",
                 "import_customers.csv", "incoming_customers.csv", "postal_abbreviations.csv"]
FORBIDDEN_NAMES = {"truth.csv"}


def _add(entries, name, p):
    with open(p, "rb") as fh:
        entries[name] = fh.read()


def _add_tree(entries, rel):
    """Add every file under the repository folder `rel` (if it exists), with the repository layout."""
    top = os.path.join(REPO, rel)
    for folder, dirs, files in os.walk(top):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        for f in sorted(files):
            p = os.path.join(folder, f)
            _add(entries, os.path.relpath(p, REPO).replace(os.sep, "/"), p)


def zip_entries():
    """The archive members as {name: bytes}. Names keep the layout of the repository, so the
    relative paths in the labs work when the unzipped folder is the working directory."""
    entries = {}
    for f in sorted(os.listdir(STUDENT_DIR)):
        p = os.path.join(STUDENT_DIR, f)
        if os.path.isfile(p) and f != "README.md":
            _add(entries, f"{ZIP_ROOT_PATH}/{f}", p)
    for f in CANONICAL_CSV:
        _add(entries, f"data/{f}", os.path.join(REPO, "data", f))
    _add_tree(entries, "data/samples")
    _add(entries, "data/capstone/incoming.csv", os.path.join(REPO, "data", "capstone", "incoming.csv"))
    _add(entries, "data/capstone/README.md", os.path.join(REPO, "data", "capstone", "README.md"))
    _add_tree(entries, "sql/setup")
    _add(entries, "README.md", os.path.join(STUDENT_DIR, "README.md"))
    return entries


def forbidden(name):
    """True when an archive member must never be in the student archive."""
    base = os.path.basename(name)
    if name.startswith("Course/Lab-Solutions/") or base in FORBIDDEN_NAMES or base in os.listdir(SOLUTION_DIR):
        return True
    if re.search(r"answer", name, re.I):
        return True
    # a case file: a file in a folder named cases/ (a lab name with CASE in it is not one)
    return any(part in ("case", "cases") for part in name.split("/")[:-1])


def build_zip(target):
    """Write a repeatable archive: sorted names, fixed times, same bytes as the source."""
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in sorted(zip_entries().items()):
            info = zipfile.ZipInfo(name, date_time=(2023, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)


def check_zip(students):
    problems = []
    if not os.path.isfile(ZIP_PATH):
        return ["Course/Lab-Files-For-Students.zip is missing (run with --rebuild-zip)"]
    expected = zip_entries()
    with zipfile.ZipFile(ZIP_PATH) as z:
        bad = z.testzip()
        if bad:
            problems.append(f"archive member {bad} is corrupt")
        found = {i.filename: z.read(i) for i in z.infolist() if not i.is_dir()}
    fresh = io.BytesIO()
    build_zip(fresh)
    with open(ZIP_PATH, "rb") as fh:
        if fh.read() != fresh.getvalue():
            problems.append("archive is not byte-for-byte a fresh rebuild (run --rebuild-zip)")
    for name in sorted(set(expected) - set(found)):
        problems.append(f"archive lacks {name}")
    for name in sorted(set(found) - set(expected)):
        problems.append(f"archive has {name}, which a fresh rebuild does not have")
    for name in sorted(set(expected) & set(found)):
        if expected[name] != found[name]:
            problems.append(f"archive content of {name} differs from its source (run --rebuild-zip)")
    for name in found:
        if forbidden(name):
            problems.append(f"archive has the forbidden file {name}")
    for f in students:
        if f"{ZIP_ROOT_PATH}/{f}" not in found:
            problems.append(f"student lab {f} is not in the archive")
    if os.path.isfile(ZIP_PATH):
        with zipfile.ZipFile(ZIP_PATH) as z:
            names = [i.filename for i in z.infolist()]
            if names != sorted(names):
                problems.append("archive members are not in sorted order")
            if any(i.date_time != (2023, 1, 1, 0, 0, 0) for i in z.infolist()):
                problems.append("archive member times are not the fixed time")
    return problems


def check_prerequisites():
    """The labs need the setup script, and the setup script needs the CSVs and the SQL it reads."""
    problems = []
    setup = read("Course", "Lab-Files-For-Students", "00-Setup-Scripts.sql")
    if read("Course", "00-Setup-Scripts.sql") != setup:
        problems.append("Course/00-Setup-Scripts.sql and the student copy differ")
    for rel in sorted(set(re.findall(r"data/[\w.-]+\.csv", setup))):
        if not os.path.isfile(path(rel)):
            problems.append(f"the setup script names {rel}, which does not exist")
    for rel in ("sql/setup/01-tables.sql", "sql/setup/02-views.sql", "exercises/env/load.py",
                "exercises/env/requirements.txt", "data/README.md"):
        if not os.path.isfile(path(rel)):
            problems.append(f"documented prerequisite {rel} is missing")
    r = subprocess.run([sys.executable, "-I", path("exercises", "test_load.py")], cwd=REPO,
                       capture_output=True, text=True)
    if r.returncode != 0:
        problems.append("exercises/test_load.py failed:\n" + "\n".join((r.stdout + r.stderr).splitlines()[-12:]))
    return problems


def run_all_notebooks():
    r = subprocess.run([sys.executable, path("exercises", "run.py"), "--all"], cwd=REPO,
                       capture_output=True, text=True)
    out = r.stdout + r.stderr
    problems = []
    if r.returncode != 0:
        problems.append("exercises/run.py --all failed:\n" + "\n".join(out.splitlines()[-30:]))
    passed = len(re.findall(r"^PASS chapter", out, re.M))
    if passed != 15:
        problems.append(f"expected 15 chapters to pass from fresh kernels, got {passed}")
    return problems


COPY_DIRS = ["data", "sql", "exercises", "_static"]
SKIP_NAMES = shutil.ignore_patterns("__pycache__", "*.pyc", ".ipynb_checkpoints", ".venv", "_build", "*.duckdb")


def build_book():
    """Copy the book sources to a temporary tree, clear outputs, and build with jupyter-book."""
    import nbformat
    problems = []
    tmp = tempfile.mkdtemp(prefix="fuzzy-book-")
    try:
        tree = os.path.join(tmp, "book")
        os.makedirs(tree)
        for f in ("_config.yml", "_toc.yml", "index.md", "requirements.txt", "favicon.ico"):
            if os.path.isfile(path(f)):
                shutil.copy(path(f), tree)
        for f in os.listdir(REPO):  # notebooks and the images they show
            p = path(f)
            if os.path.isfile(p) and re.search(r"\.(ipynb|png|jpg|jpeg|gif|svg)$", f, re.I):
                shutil.copy(p, tree)
        for d in COPY_DIRS:
            if os.path.isdir(path(d)):
                shutil.copytree(path(d), os.path.join(tree, d), ignore=SKIP_NAMES)
        for name in TOC_ORDER:  # no saved output counts
            nbp = os.path.join(tree, name + ".ipynb")
            nb = nbformat.read(nbp, as_version=4)
            for cell in nb.cells:
                if cell.cell_type == "code":
                    cell.outputs = []
                    cell.execution_count = None
            nbformat.write(nb, nbp)
        env = dict(os.environ, PYTHONPATH=tree + os.pathsep + os.environ.get("PYTHONPATH", ""))
        cmd = [sys.executable, "-c", "from jupyter_book.cli.main import main; main()",
               "build", tree, "--all", "--builder", "html"]
        # Not -W: the original prose has markup warnings that are not execution errors.
        # A cell error stops the build (allow_errors: false). A reported error also fails.
        r = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, text=True)
        out = r.stdout + r.stderr
        errors = [ln for ln in out.splitlines() if re.search(r"Execution Failed|CellExecutionError|Traceback", ln)]
        markup = [ln for ln in out.splitlines() if re.search(r"\bERROR\b", ln)]
        for ln in markup:  # a reader-visible prose markup problem: report it, do not fail the build
            print("  note (markup, not an execution error): " + re.sub(r"\x1b\[[0-9;]*m", "", ln).replace(tmp, "."))
        if r.returncode != 0 or errors:
            problems.append("jupyter-book build failed:\n" + "\n".join((errors or out.splitlines())[-40:]))
        else:
            html = os.path.join(tree, "_build", "html")
            for name in TOC_ORDER:
                if not os.path.isfile(os.path.join(html, name + ".html")):
                    problems.append(f"the build has no page for {name}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return problems


def check_repo_clean():
    """The checks must leave no generated file in the repository."""
    r = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=REPO,
                       capture_output=True, text=True)
    bad = [line for line in r.stdout.splitlines()
           if re.search(r"(_build/|\.duckdb|\.html$|__pycache__|\.ipynb_checkpoints)", line)]
    return [f"generated file in the repository: {line}" for line in bad]


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--static", action="store_true", help="skip the notebook runs and the book build")
    ap.add_argument("--rebuild-zip", action="store_true", help="make the student archive from its source folder")
    args = ap.parse_args(argv)

    if args.rebuild_zip:
        build_zip(ZIP_PATH)
        print(f"wrote {os.path.relpath(ZIP_PATH, REPO)}")

    steps = [
        ("TOC and build config", check_toc_config),
        ("chapter titles", check_titles),
        ("local links", check_links),
        ("labs and student archive", check_labs),
        ("prerequisites", check_prerequisites),
    ]
    if not args.static:
        steps += [("15 notebooks from fresh kernels", run_all_notebooks),
                  ("clean book build", build_book)]
    steps.append(("no generated files", check_repo_clean))

    failed = 0
    for label, fn in steps:
        problems = fn()
        if problems:
            failed += 1
            print(f"FAIL {label}")
            for p in problems:
                print("  - " + p.replace("\n", "\n    "))
        else:
            print(f"PASS {label}")
    print()
    if failed:
        print(f"{failed} of {len(steps)} checks failed")
        return 1
    print(f"all {len(steps)} checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
