#!/usr/bin/env python3
"""Check that a voice pass kept the author's text and code, and that added text follows the mechanical rules.

Run me when: you change the Markdown or the code cells of a chapter notebook, or an original-text record.

    python3 exercises/check_voice.py 03       # one chapter
    python3 exercises/check_voice.py --all    # chapters 00 to 14

A paragraph is a block of a Markdown cell between blank lines. The check fails when:

1. A paragraph of the baseline notebook (the snapshot in exercises/baseline/) is not verbatim in the notebook now and has
   no row in exercises/original-text/NN.tsv (matched by the SHA-256), or a row has no matching
   baseline paragraph.
2. The code cells differ from the code cells at the commit where the plan started (the merge base of
   HEAD and main), and exercises/cases/NN/container.md does not name the case ID of each changed
   cell. This part is skipped, with a printed line, when the merge base is HEAD (for example on main
   after the merge) or when it cannot be found (no `main`, no Git, or one commit only).
3. An added paragraph holds "the original book chose" or "for the author", or is made only of bold
   labels and code spans with fewer than 8 other words (see plans/container-course/voice.md).
   The label rule looks only at paragraphs that are not in the notebook at the start commit,
   because earlier text is not new (the chapter steps repair it). It is skipped with part 2.
   The banned phrases are always checked.

The check prints the count of original, changed and added paragraphs. The exit code is 0 when all
chapters pass and 1 when one fails.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # when imported as exercises.check_voice
REPO = os.path.dirname(HERE)

import baseline as baseline_snapshot  # noqa: E402

BASELINE = None  # None: the snapshot in exercises/baseline/. A commit id reads that commit with Git (tests only).
CHAPTERS = [f"{n:02d}" for n in range(15)]
BANNED = ("the original book chose", "for the author")
MIN_WORDS = 8
CASE_CALL = re.compile(r"""case\(\s*['"]([^'"]+)['"]""")


# ---------------------------------------------------------------- reading

def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout


def notebook_at(repo, commit, name):
    """Return the parsed notebook `name` at `commit`, or None when it did not exist there.

    `commit` None means the baseline snapshot."""
    if commit is None:
        return baseline_snapshot.notebook(name) if baseline_snapshot.has(name) else None
    try:
        return json.loads(git(repo, "show", f"{commit}:{name}"))
    except subprocess.CalledProcessError:
        return None


def source_of(cell):
    src = cell["source"]
    return "".join(src) if isinstance(src, list) else src


def paragraphs(nb):
    """The paragraphs of all Markdown cells, in order. Fenced blocks with blank lines split like any text."""
    out = []
    for cell in nb["cells"]:
        if cell["cell_type"] == "markdown":
            for block in re.split(r"\n\s*\n", source_of(cell)):
                if block.strip():
                    out.append(block.strip())
    return out


def code_cells(nb):
    return [source_of(c) for c in nb["cells"] if c["cell_type"] == "code"]


def sha12(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def read_record(path):
    """Return the rows of an original-text file as a list of dicts. A missing file gives None."""
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    header = lines[0].split("\t") if lines else []
    rows = []
    for line in lines[1:]:
        if line.strip():
            cells = line.split("\t")
            rows.append(dict(zip(header, cells)))
    return rows if header == ["paragraph", "sha", "class", "reason"] else None


# ---------------------------------------------------------------- the three checks

def check_original(base, now, rows):
    """Check 1. Return (problems, changed count)."""
    problems = []
    if rows is None:
        return ["the original-text record is missing, or its header is not paragraph, sha, class, reason"], 0
    present = set(now)
    changed = [p for p in base if p not in present]
    recorded = {r.get("sha"): r for r in rows}
    base_sha = {sha12(p) for p in base}
    for p in changed:
        if sha12(p) not in recorded:
            problems.append("baseline paragraph changed with no row in the record: "
                            + " ".join(p.split()[:12]))
    for r in rows:
        if r.get("sha") not in base_sha:
            problems.append(f"row has no matching baseline paragraph: {r.get('paragraph')} ({r.get('sha')})")
        elif r.get("class") not in {"dialect", "defect", "setup", "screenshot", "removed"}:
            problems.append(f"row has an unknown class '{r.get('class')}': {r.get('paragraph')}")
    return problems, len(changed)


def case_ids(source):
    return CASE_CALL.findall(source)


def check_code(start_cells, now_cells, container_text):
    """Check 2. A changed code cell must have a case ID that container.md names."""
    problems = []
    start_set, now_set = set(start_cells), set(now_cells)
    changed = [c for c in start_cells if c not in now_set] + [c for c in now_cells if c not in start_set]
    for cell in changed:
        ids = case_ids(cell)
        first = cell.strip().splitlines()[0] if cell.strip() else "(empty cell)"
        if not ids:
            problems.append(f"a code cell changed and has no case ID: {first[:70]}")
        elif container_text is None:
            problems.append(f"code cell of {', '.join(ids)} changed and there is no container.md")
        else:
            for cid in ids:
                if cid not in container_text:
                    problems.append(f"code cell of {cid} changed and container.md does not name {cid}")
    if not changed and start_cells != now_cells:
        problems.append("the code cells were reordered or repeated")
    return problems


def strip_labels(paragraph):
    """Remove bold spans and code spans. Return (text left, number of removed spans)."""
    count = 0

    def drop(m):
        nonlocal count
        count += 1
        return " "
    text = re.sub(r"\*\*[^*]+\*\*|`[^`]+`", drop, paragraph)
    return text, count


def check_added(base, now, start=None):
    """Check 3. Return (problems, added count).

    The banned phrases are checked in every added paragraph. The label rule is checked only in
    paragraphs that are not in `start` (the paragraphs at the start commit), so that text that the
    plan did not write is not blamed. With start=None the label rule is skipped."""
    base_set = set(base)
    start_set = None if start is None else set(start)
    added = [p for p in now if p not in base_set]
    problems = []
    for p in added:
        label = " ".join(p.split()[:10])
        low = p.lower()
        for phrase in BANNED:
            if phrase in low:
                problems.append(f"added paragraph holds '{phrase}': {label}")
        if start_set is None or p in start_set:
            continue
        if p.startswith(("```", ":::", "#", "|", "<", "!"))or p.startswith(("- ", "* ", "1. ")):
            continue  # a code block, a directive, a heading, a table, a list or an image
        rest, spans = strip_labels(p)
        bold = re.search(r"\*\*[^*]+\*\*", p)
        words = [w for w in re.findall(r"[A-Za-z0-9']+", rest)]
        if bold and spans and len(words) < MIN_WORDS:
            problems.append(f"added paragraph is only bold labels and code with {len(words)} other words: {label}")
    return problems, len(added)


# ---------------------------------------------------------------- git and files

def start_commit(repo):
    """The commit where the plan started: the merge base of HEAD and main.

    Return (commit, "") or (None, reason). The reason says why there is no start commit: HEAD is
    the merge base, or the merge base cannot be found (no Git, no `main`, no common ancestor)."""
    try:
        base = git(repo, "merge-base", "HEAD", "main").strip()
        head = git(repo, "rev-parse", "HEAD").strip()
    except (subprocess.CalledProcessError, OSError):
        return None, "no merge base of HEAD and main in this repository"
    return (None, "HEAD is the start commit") if base == head else (base, "")


def check_chapter(nn, repo=REPO, baseline=BASELINE, start=False, out=print):
    """Check one chapter. Return a list of problems. `start` is the start commit, None to skip, or False to find it."""
    names = sorted(glob.glob(os.path.join(repo, f"{nn}-*.ipynb")))
    if not names:
        return [f"no notebook {nn}-*.ipynb"]
    name = os.path.basename(names[0])
    with open(names[0], encoding="utf-8") as f:
        now_nb = json.load(f)
    base_nb = notebook_at(repo, baseline, name)
    if base_nb is None:
        return [f"{name} does not exist in the baseline"]
    base, now = paragraphs(base_nb), paragraphs(now_nb)
    problems = []
    found, changed = check_original(base, now, read_record(os.path.join(repo, "exercises", "original-text", nn + ".tsv")))
    problems += found
    reason = "HEAD is the start commit"
    if start is False:
        start, reason = start_commit(repo)
    start_nb = None if start is None else notebook_at(repo, start, name)
    found, added = check_added(base, now, None if start_nb is None else paragraphs(start_nb))
    problems += found

    if start is None:
        out(f"  {nn}: code check and label check skipped ({reason})")
    else:
        if start_nb is None:
            problems.append(f"{name} does not exist at the start commit {start}")
        else:
            container = os.path.join(repo, "exercises", "cases", nn, "container.md")
            text = None
            if os.path.isfile(container):
                with open(container, encoding="utf-8") as f:
                    text = f.read()
            problems += check_code(code_cells(start_nb), code_cells(now_nb), text)
    out(f"  {nn}: original {len(base)}, changed {changed}, added {added}")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("chapter", nargs="?", help="chapter number, for example 03")
    ap.add_argument("--all", action="store_true", help="check chapters 00 to 14")
    args = ap.parse_args(argv)
    if args.all:
        chapters = CHAPTERS
    elif args.chapter:
        chapters = [args.chapter.zfill(2)]
    else:
        ap.error("give a CHAPTER or --all")
    failed = []
    for nn in chapters:
        problems = check_chapter(nn)
        if problems:
            failed.append(nn)
            print(f"FAIL chapter {nn}")
            for p in problems:
                print("  - " + p)
        else:
            print(f"PASS chapter {nn}")
    if failed:
        print(f"{len(failed)} of {len(chapters)} failed: {', '.join(failed)}")
        return 1
    print(f"all {len(chapters)} passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
