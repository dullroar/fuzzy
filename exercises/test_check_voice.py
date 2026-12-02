#!/usr/bin/env python3
"""Check that check_voice.py finds each kind of failure.

Run me when: exercises/check_voice.py changes.

    python3 exercises/test_check_voice.py

Part one uses small fixtures. Part two builds a temporary Git repository with a baseline commit, a
start commit on main and a topic branch, and runs the whole chapter check on a copy of a notebook.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

from exercises import check_voice as cv  # noqa: E402

FAILURES = []


def expect(name, problems, *needles):
    """needles empty: no problem expected. Otherwise every needle must be in the problems."""
    text = "\n".join(problems).lower()
    if needles:
        good = bool(problems) and all(n.lower() in text for n in needles)
    else:
        good = not problems
    print(("ok    " if good else "FAIL  ") + name + ("" if good else f": {problems}"))
    if not good:
        FAILURES.append(name)


def row(paragraph, cls="dialect"):
    return {"paragraph": " ".join(paragraph.split()[:12]), "sha": cv.sha12(paragraph),
            "class": cls, "reason": "test"}


def test_original():
    base = ["First paragraph of the book, kept.", "Second paragraph that changes a lot in the edition today.",
            "Third paragraph, also kept."]
    now = ["First paragraph of the book, kept.", "A new sentence in the voice.", "Third paragraph, also kept."]
    rows = [row(base[1])]
    problems, changed = cv.check_original(base, now, rows)
    expect("a recorded change passes", problems)
    expect("changed count", [] if changed == 1 else [str(changed)])
    problems, _ = cv.check_original(base, now, [])
    expect("a changed paragraph with no row fails", problems, "no row", "Second paragraph")
    problems, _ = cv.check_original(base, now, rows + [row("A paragraph that was never in the baseline")])
    expect("a row with no baseline paragraph fails", problems, "no matching baseline paragraph")
    problems, _ = cv.check_original(base, now, [row(base[1], "odd")])
    expect("an unknown class fails", problems, "unknown class")
    problems, _ = cv.check_original(base, base, [])
    expect("an unchanged chapter needs only the header", problems)
    problems, _ = cv.check_original(base, now, None)
    expect("a missing record fails", problems, "missing")


def test_code():
    start = ["x = 1", "case('NB03-C001')", "case('NB03-C002')"]
    problems = cv.check_code(start, list(start), None)
    expect("same code cells pass", problems)
    changed = ["x = 1", "case('NB03-C001')", "case('NB03-C002', 'A caption')"]
    problems = cv.check_code(start, changed, "Case NB03-C002 now has a caption.")
    expect("a changed cell named in container.md passes", problems)
    problems = cv.check_code(start, changed, "Nothing about the cases here.")
    expect("a changed cell not named fails", problems, "NB03-C002", "does not name")
    problems = cv.check_code(start, changed, None)
    expect("a changed cell with no container.md fails", problems, "no container.md")
    problems = cv.check_code(start, ["x = 2", "case('NB03-C001')", "case('NB03-C002')"], "NB03-C001 NB03-C002")
    expect("a changed cell with no case ID fails", problems, "no case ID")
    expect("a removed cell with no mention fails", cv.check_code(start, start[:2], "x"), "NB03-C002")
    expect("a removed cell that is named passes", cv.check_code(start, start[:2], "NB03-C002"))


def test_added():
    base = ["An original paragraph."]
    good = ["An original paragraph.",
            "Before you run it, **predict** the three codes. Then **change** `'Garcia Lopez'` and see which moves."]
    problems, added = cv.check_added(base, good, base)
    expect("a sentence with labels passes", problems)
    expect("added count", [] if added == 1 else [str(added)])
    weak = base + ["**Predict** the codes. **Change** `'Lopez'`. **Check** the result."]
    problems, _ = cv.check_added(base, weak, base)
    expect("only labels and code fails", problems, "only bold labels")
    problems, _ = cv.check_added(base, weak, weak)
    expect("a label paragraph that is already at the start commit is not new", problems)
    problems, _ = cv.check_added(base, weak)
    expect("the label rule is skipped with no start commit", problems)
    problems, _ = cv.check_added(base, base + ["Here the original book chose a dialect, and I stay with it."])
    expect("'the original book chose' fails", problems, "the original book chose")
    problems, _ = cv.check_added(base, base + ["This query is for the author to read, and for you to run later."])
    expect("'for the author' fails", problems, "for the author")
    problems, _ = cv.check_added(base, base + ["```sql\nSELECT 1\n```"])
    expect("a code block is not a label paragraph", problems)


def run(repo, *args):
    subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True)


def notebook(markdown, code):
    cells = [{"cell_type": "markdown", "metadata": {}, "source": m} for m in markdown]
    cells += [{"cell_type": "code", "metadata": {}, "source": c, "outputs": [], "execution_count": None}
              for c in code]
    return {"cells": cells, "metadata": {}, "nbformat": 4, "nbformat_minor": 5}


def write(repo, rel, text):
    path = os.path.join(repo, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def test_git_repo():
    name = "03-Names.ipynb"
    orig = ["An original paragraph of the book.", "Another original paragraph, the one I will change."]
    code = ["x = 1", "case('NB03-C001')"]
    with tempfile.TemporaryDirectory(prefix="fuzzy voice ") as repo:
        run(repo, "init", "-q", "-b", "main")
        run(repo, "config", "user.email", "test@example.com")
        run(repo, "config", "user.name", "Test")
        write(repo, name, json.dumps(notebook(orig, code)))
        run(repo, "add", "-A")
        run(repo, "commit", "-q", "-m", "baseline")
        baseline = subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"], capture_output=True, text=True,
                                  check=True).stdout.strip()
        run(repo, "checkout", "-q", "-b", "topic")
        quiet = lambda *_: None  # noqa: E731

        # On the start commit itself the code part is skipped.
        write(repo, "exercises/original-text/03.tsv", "paragraph\tsha\tclass\treason\n")
        problems = cv.check_chapter("03", repo, baseline, out=quiet)
        expect("the notebook as it was passes", problems)
        messages = []
        cv.check_chapter("03", repo, baseline, out=messages.append)
        expect("the code part is skipped on the start commit",
               [] if any("skipped" in m for m in messages) else ["not skipped"])

        # Now change the notebook: a new voice paragraph, a changed original and a changed code cell.
        run(repo, "add", "-A")
        run(repo, "commit", "-q", "-m", "record")
        voice = "Before you run it, **predict** the answer. Then **change** `x` and see what moves."
        changed = notebook([orig[0], "A reworded paragraph that the DuckDB edition needs.", voice],
                           ["x = 2", "case('NB03-C001')"])
        write(repo, name, json.dumps(changed))
        problems = cv.check_chapter("03", repo, baseline, out=quiet)
        expect("failure 1: a changed paragraph with no row", problems, "no row")
        expect("failure 2: a changed code cell with no case ID", problems, "no case ID")

        # Repair 1 and 2: record the paragraph. The changed cell has no case ID, so make the change a case.
        write(repo, "exercises/original-text/03.tsv",
              "paragraph\tsha\tclass\treason\n"
              + "\t".join(row(orig[1])[k] for k in ("paragraph", "sha", "class", "reason")) + "\n")
        changed = notebook([orig[0], "A reworded paragraph that the DuckDB edition needs.", voice],
                           ["x = 1", "case('NB03-C001', 'A caption')"])
        write(repo, name, json.dumps(changed))
        problems = cv.check_chapter("03", repo, baseline, out=quiet)
        expect("failure 2: a changed case cell that container.md does not name", problems, "NB03-C001")
        write(repo, "exercises/cases/03/container.md", "The case NB03-C001 shows a caption.\n")
        problems = cv.check_chapter("03", repo, baseline, out=quiet)
        expect("a recorded paragraph and a named cell pass", problems)

        # Failure 3: an added paragraph with only labels, then one with a banned phrase.
        weak = notebook([orig[0], "A reworded paragraph that the DuckDB edition needs.", voice,
                         "**Predict** the codes. **Change** `'Lopez'`."], ["x = 1", "case('NB03-C001', 'A caption')"])
        write(repo, name, json.dumps(weak))
        problems = cv.check_chapter("03", repo, baseline, out=quiet)
        expect("failure 3: an added paragraph of only labels", problems, "only bold labels")
        bad = notebook([orig[0], "A reworded paragraph that the DuckDB edition needs.", voice,
                        "This is where the original book chose SQL Server, and I will say so."],
                       ["x = 1", "case('NB03-C001', 'A caption')"])
        write(repo, name, json.dumps(bad))
        problems = cv.check_chapter("03", repo, baseline, out=quiet)
        expect("failure 3: an added paragraph with a banned phrase", problems, "the original book chose")


def main():
    test_original()
    test_code()
    test_added()
    test_git_repo()
    if FAILURES:
        print(f"\n{len(FAILURES)} check(s) failed: {', '.join(FAILURES)}")
        return 1
    print("\nall checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
