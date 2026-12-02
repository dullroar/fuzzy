#!/usr/bin/env python3
"""Build the PDF and EPUB files of the three documents.

Run me when: you want the PDF and EPUB files of the book, the study guides or the curriculum, or want to know that the committed files are current.

    python3 book/build.py             build all documents; write the six files to the repository root
    python3 book/build.py --scratch   build in a temporary folder and run the checks; change nothing in the repository
    python3 book/build.py --check     build in a temporary folder and compare with the six committed files
    python3 book/build.py --only book,curriculum   limit the documents

The tool runs on the host with the standard library only. The real work runs in the `book` target
of the container (`exercises/container.py exec --target book`): each notebook runs from a fresh kernel
with its saved outputs cleared, then pandoc and WeasyPrint make the files. A document whose sources do
not exist yet is skipped with a printed line. With --check a missing document fails.

Documents and files (the date comes from book/metadata.yaml, so a build is repeatable):
    book          index.md, then the 15 notebooks in the order of _toc.yml
    study-guides  study-guides/README.md, then the 14 guides in chapter order
    curriculum    docs/curriculum.md

Exit code 0: all built documents pass the checks. 1: a check failed. 2: a tool problem.
"""
import argparse
import html.parser
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import render  # noqa: E402  (its pure functions are standard library only)

# name: (file stem, title of the document)
DOCUMENTS = {
    "book": ("fuzzy-data-matching-with-sql", "Fuzzy Data Matching With SQL"),
    "study-guides": ("fuzzy-data-matching-with-sql-study-guides",
                     "Fuzzy Data Matching With SQL: Study Guides"),
    "curriculum": ("curriculum", "Fuzzy Data Matching With SQL: Self-Study Curriculum"),
}
NOT_CONTENT = ("nav.xhtml", "title_page.xhtml", "cover.xhtml")


def output_names(name):
    stem = DOCUMENTS[name][0]
    return stem + ".pdf", stem + ".epub"


def toc_stems(toc_text):
    """The notebook names of `_toc.yml`, in order, without the extension."""
    return re.findall(r"^\s*-\s+file:\s*(\S+)\s*$", toc_text, flags=re.M)


def guide_files(readme_text):
    """The guide file names in the table of study-guides/README.md, in order."""
    found = []
    for name in re.findall(r"^\|\s*\[([^\]]+\.md)\]\(", readme_text, flags=re.M):
        if name not in found:
            found.append(name)
    return found


def document_sources(name, repo=REPO):
    """Return (sources, missing): repository paths in reading order, and the ones that do not exist."""
    def read(rel):
        path = os.path.join(repo, *rel.split("/"))
        if not os.path.isfile(path):
            return None
        with open(path, encoding="utf-8") as f:
            return f.read()

    sources = []
    if name == "book":
        toc = read("_toc.yml")
        if toc is None:
            return ["_toc.yml"], ["_toc.yml"]
        sources = ["index.md"]
        for stem in toc_stems(toc):
            if stem != "index":
                sources.append(stem + ".ipynb")
    elif name == "study-guides":
        sources = ["study-guides/README.md"]
        readme = read("study-guides/README.md")
        if readme is not None:
            sources += ["study-guides/" + g for g in guide_files(readme)]
        if len(sources) == 1:  # no table: the guides are not planned in this checkout
            sources.append("study-guides/01-*.md")
    elif name == "curriculum":
        sources = ["docs/curriculum.md"]
    else:
        raise KeyError(name)
    missing = [s for s in sources if not os.path.isfile(os.path.join(repo, *s.split("/")))]
    return sources, missing


# ---------------------------------------------------------------- comparison

def _norm(text):
    return re.sub(r"\s+", " ", text).strip()


def compare_pdf_facts(old, new):
    """Compare the facts of two PDFs: the page count and the text. Return a list of problems."""
    problems = []
    if old["pages"] != new["pages"]:
        problems.append(f"page count differs: committed {old['pages']}, new {new['pages']}")
    a, b = _norm(old["text"]), _norm(new["text"])
    if a != b:
        at = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        problems.append("text differs near: committed '" + a[max(0, at - 30):at + 40] +
                        "' / new '" + b[max(0, at - 30):at + 40] + "'")
    return problems


class _Text(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ("style", "script"):
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def xhtml_text(data):
    parser = _Text()
    parser.feed(data.decode("utf-8"))
    return _norm(" ".join(parser.parts))


def epub_members(path):
    with zipfile.ZipFile(path) as z:
        return z.namelist()


def is_content_member(name):
    return name.endswith(".xhtml") and os.path.basename(name) not in NOT_CONTENT


def compare_epub(old_path, new_path):
    """Compare two EPUB files: the member list, and the text of each content member."""
    problems = []
    with zipfile.ZipFile(old_path) as a, zipfile.ZipFile(new_path) as b:
        old_names, new_names = a.namelist(), b.namelist()
        if sorted(old_names) != sorted(new_names):
            only_old = sorted(set(old_names) - set(new_names))
            only_new = sorted(set(new_names) - set(old_names))
            problems.append(f"member list differs: only committed {only_old[:5]}, only new {only_new[:5]}")
        for name in sorted(set(old_names) & set(new_names)):
            if is_content_member(name):
                x, y = xhtml_text(a.read(name)), xhtml_text(b.read(name))
                if x != y:
                    at = next((i for i, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
                    problems.append(f"text of {name} differs near: committed '{x[max(0, at - 30):at + 40]}'"
                                    f" / new '{y[max(0, at - 30):at + 40]}'")
    return problems


# ---------------------------------------------------------------- checks

def titles_problems(expected, found):
    """Check 1: each title is there, in order, one time, as a top heading."""
    norm = lambda s: _norm(s).lower()
    exp, got = [norm(t) for t in expected], [norm(t) for t in found]
    problems = []
    for t in exp:
        if got.count(t) != 1:
            problems.append(f"title '{t}' is a top heading {got.count(t)} times, not 1")
    order = [t for t in got if t in exp]
    if not problems and order != exp:
        problems.append("the titles are not in the expected order")
    return problems


def text_problems(text, label):
    """Check 2 (text part): no unexpected error text."""
    return [f"{label}: the text holds '{n}'" for n in render.UNEXPECTED if n in text]


def pdf_problems(facts, expected_titles, label):
    """Checks 1 to 3 on the facts of one PDF."""
    problems = text_problems(facts["text"], label)
    flat = _norm(facts["text"])
    pos = 0
    for t in expected_titles:
        i = flat.find(_norm(t), pos)
        if i < 0:
            problems.append(f"{label}: title '{t}' is not in the text, or not in order")
        else:
            pos = i + len(t)
    if facts["fonts"] == 0:
        problems.append(f"{label}: the PDF lists no fonts")
    if facts["unembedded"]:
        problems.append(f"{label}: fonts not embedded: {', '.join(facts['unembedded'][:5])}")
    if facts["outside"]:
        first = facts["outside"][0]
        problems.append(f"{label}: {len(facts['outside'])} words are outside the page box "
                        f"(first: '{first[1]}' on page {first[0]})")
    return problems


class _Refs(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.files, self.links, self.h1, self._h1 = [], [], [], False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "img" and a.get("src"):
            self.files.append(a["src"])
        if tag == "link" and a.get("href") and "stylesheet" in (a.get("rel") or ""):
            self.files.append(a["href"])
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag == "h1" and "title" not in (a.get("class") or "").split():
            self._h1 = True
            self.h1.append("")

    def handle_endtag(self, tag):
        if tag == "h1":
            self._h1 = False

    def handle_data(self, data):
        if self._h1:
            self.h1[-1] += data


def epub_problems(path, expected_titles, label):
    """Checks 1, 2 and 4 on one EPUB."""
    problems = []
    try:
        z = zipfile.ZipFile(path)
    except zipfile.BadZipFile:
        return [f"{label}: not a valid zip file"]
    with z:
        names = z.namelist()
        if z.testzip() is not None:
            problems.append(f"{label}: a member is damaged: {z.testzip()}")
        if not names or names[0] != "mimetype":
            problems.append(f"{label}: 'mimetype' is not the first member")
        elif z.getinfo("mimetype").compress_type != zipfile.ZIP_STORED:
            problems.append(f"{label}: 'mimetype' is compressed")
        h1 = []
        for name in names:
            if not name.endswith(".xhtml"):
                continue
            data = z.read(name).decode("utf-8")
            refs = _Refs()
            refs.feed(data)
            base = os.path.dirname(name)
            for ref in refs.files + [r for r in refs.links if not render.SCHEME.match(r)
                                     and not r.startswith("#")]:
                target = os.path.normpath(os.path.join(base, ref.split("#")[0])).replace(os.sep, "/")
                if ref.split("#")[0] and target not in names:
                    problems.append(f"{label}: {name} names '{ref}', which is not in the file")
            if is_content_member(name):
                h1 += refs.h1
                problems += text_problems(xhtml_text(z.read(name)), f"{label}:{name}")
        problems += [f"{label}: {p}" for p in titles_problems(expected_titles, h1)]
    return problems


# ---------------------------------------------------------------- the container

def container(args, out_dir):
    """Run a command in the book target with out_dir mounted at /out."""
    cmd = [sys.executable, os.path.join(REPO, "exercises", "container.py"), "exec", "--target", "book",
           "--out", out_dir, "--"] + args
    return subprocess.run(cmd, capture_output=True, text=True)


def build_in_container(name, sources, out_dir):
    title = DOCUMENTS[name][1]
    stem = DOCUMENTS[name][0]
    result = container(["python3", "book/render.py", "build", "--name", stem, "--title", title,
                        "--out", "/out"] + sources, out_dir)
    return result


def analyze_in_container(directory):
    result = container(["python3", "book/render.py", "analyze", "--dir", "/out"], directory)
    path = os.path.join(directory, "analysis.json")
    if result.returncode != 0 or not os.path.isfile(path):
        raise RuntimeError("the PDF analysis failed:\n" + (result.stderr or result.stdout)[-1500:])
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- main

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--scratch", action="store_true", help="build in a temporary folder and run the checks")
    mode.add_argument("--check", action="store_true", help="compare a fresh build with the committed files")
    parser.add_argument("--only", help="comma-separated documents: " + ", ".join(DOCUMENTS))
    args = parser.parse_args(argv)
    names = list(DOCUMENTS)
    if args.only:
        names = [n.strip() for n in args.only.split(",")]
        unknown = [n for n in names if n not in DOCUMENTS]
        if unknown:
            parser.error("unknown document: " + ", ".join(unknown))

    failures, built = [], []
    tmp = tempfile.mkdtemp(prefix="fuzzy-book-build-")
    try:
        new_dir = os.path.join(tmp, "new")
        os.makedirs(new_dir)
        for name in names:
            sources, missing = document_sources(name)
            if missing:
                if args.check:
                    failures.append(f"{name}: sources are missing: {', '.join(missing[:4])}")
                else:
                    print(f"skipped {name}: the sources do not exist yet ({', '.join(missing[:3])}"
                          f"{', ...' if len(missing) > 3 else ''})")
                continue
            print(f"building {name} ({len(sources)} sources) ...", flush=True)
            result = build_in_container(name, sources, new_dir)
            for line in result.stdout.splitlines():
                if line.startswith("PROBLEM: "):
                    failures.append(line[9:])
            if result.returncode not in (0, 1):
                sys.stderr.write(result.stderr[-2000:])
                print(f"the container run for {name} failed (exit {result.returncode})", file=sys.stderr)
                return 2
            if result.returncode == 1 and not any(line.startswith("PROBLEM: ")
                                                  for line in result.stdout.splitlines()):
                failures.append(f"{name}: the build failed:\n{result.stderr[-1500:]}")
            built.append(name)

        facts = analyze_in_container(new_dir) if built else {}
        for name in built:
            pdf, epub = output_names(name)
            manifest_path = os.path.join(new_dir, DOCUMENTS[name][0] + ".manifest.json")
            if not os.path.isfile(manifest_path) or pdf not in facts:
                failures.append(f"{name}: the build wrote no output")
                continue
            with open(manifest_path, encoding="utf-8") as f:
                manifest = json.load(f)
            failures += titles_problems(manifest["titles"], manifest["h1"])
            failures += pdf_problems(facts[pdf], manifest["titles"], pdf)
            failures += epub_problems(os.path.join(new_dir, epub), manifest["titles"], epub)

        if args.check:
            old_dir = os.path.join(tmp, "old")
            os.makedirs(old_dir)
            for name in built:
                for fname in output_names(name):
                    src = os.path.join(REPO, fname)
                    if os.path.isfile(src):
                        shutil.copy(src, os.path.join(old_dir, fname))
                    else:
                        failures.append(f"{fname}: the committed file is missing")
            old_facts = analyze_in_container(old_dir) if built else {}
            for name in built:
                pdf, epub = output_names(name)
                if pdf in old_facts and pdf in facts:
                    failures += [f"{pdf}: {p}" for p in compare_pdf_facts(old_facts[pdf], facts[pdf])]
                if os.path.isfile(os.path.join(old_dir, epub)) and os.path.isfile(os.path.join(new_dir, epub)):
                    failures += [f"{epub}: {p}" for p in
                                 compare_epub(os.path.join(old_dir, epub), os.path.join(new_dir, epub))]
        elif not args.scratch and not failures:
            for name in built:
                for fname in output_names(name):
                    shutil.copy(os.path.join(new_dir, fname), os.path.join(REPO, fname))
                    print(f"wrote {fname}")
    except RuntimeError as err:
        print(str(err), file=sys.stderr)
        return 2
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    if failures:
        print(f"\n{len(failures)} problems:")
        for f in failures:
            print("  - " + f)
        return 1
    print(f"ok: {len(built)} document(s) built and checked" +
          (f", {len(names) - len(built)} skipped" if len(built) < len(names) else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
