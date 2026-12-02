#!/usr/bin/env python3
"""Check that the voice pass of a chapter was done and recorded.

Run me when: you finished the voice pass of a chapter (plan container-course, steps 25-voice-NN).

    python3 exercises/check_voice_record.py NN

The record is exercises/cases/NN/voice.md. It has one table row for each paragraph that is in
the notebook now and is not in the baseline book (the snapshot in exercises/baseline/):

    | First words | Disposition | Reason |

"First words" holds the first six words of the paragraph as it is now. "Disposition" is
`reworded` or `kept`. A `kept` row needs a reason.

The check fails when:
1. an added paragraph has no row, or a row matches no added paragraph;
2. a `kept` row has no reason;
3. fewer than half of the added paragraphs are `reworded`;
4. a `reworded` paragraph is the same text as at the start of the plan (the commit from
   `git merge-base HEAD main`). On `main` after the merge, or when no merge base exists, this part is skipped with a printed line.

The exit code is 0 when the record is complete and 1 when it is not.
"""
import glob
import json
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import baseline


def git(*args):
    r = subprocess.run(["git", "-C", REPO, *args], capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed: {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout.decode("utf-8")


def paragraphs(nb):
    out = []
    for cell in nb["cells"]:
        if cell["cell_type"] == "markdown":
            out += [p.strip() for p in "".join(cell["source"]).split("\n\n") if p.strip()]
    return out


def words(text, n=6):
    return " ".join(re.sub(r"[|`*_]", "", text).split()[:n]).lower()


def main():
    if len(sys.argv) != 2 or not re.fullmatch(r"\d\d", sys.argv[1]):
        raise SystemExit(__doc__)
    nn = sys.argv[1]
    names = glob.glob(os.path.join(REPO, f"{nn}-*.ipynb"))
    if len(names) != 1:
        raise SystemExit(f"FAIL: no single notebook for chapter {nn}")
    name = os.path.basename(names[0])
    now = paragraphs(json.load(open(names[0], encoding="utf-8")))
    base = set(paragraphs(baseline.notebook(name)))
    added = [p for p in now if p not in base]

    record = os.path.join(REPO, "exercises", "cases", nn, "voice.md")
    if not os.path.exists(record):
        print(f"FAIL: {os.path.relpath(record, REPO)} does not exist ({len(added)} added paragraphs need a row)")
        return 1
    rows = []
    for line in open(record, encoding="utf-8"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) >= 3 and cells[1].lower() in ("reworded", "kept"):
            rows.append((words(cells[0]), cells[1].lower(), cells[2]))

    problems = []
    keys = {}
    for p in added:
        keys.setdefault(words(p), []).append(p)
    row_keys = {}
    for key, disposition, reason in rows:
        row_keys.setdefault(key, []).append((disposition, reason))
        if disposition == "kept" and not reason:
            problems.append(f"kept row without a reason: {key!r}")
    for key, ps in keys.items():
        if len(row_keys.get(key, [])) < len(ps):
            problems.append(f"added paragraph has no row: {key!r}")
    for key in row_keys:
        if key not in keys:
            problems.append(f"row matches no added paragraph: {key!r}")

    reworded = [k for k, d, _ in rows if d == "reworded" and k in keys]
    if added and len(reworded) * 2 < len(added):
        problems.append(f"only {len(reworded)} of {len(added)} added paragraphs are reworded (at least half is necessary)")

    try:
        start = git("merge-base", "HEAD", "main").strip()
        head = git("rev-parse", "HEAD").strip()
    except (SystemExit, OSError):
        start, head = None, None
        print("  start-of-plan comparison skipped (no merge base of HEAD and main in this repository)")
    if start is None:
        pass
    elif start == head:
        print("  start-of-plan comparison skipped (HEAD is on main)")
    else:
        before = set(paragraphs(json.loads(git("show", f"{start}:{name}"))))
        for key in reworded:
            for p in keys[key]:
                if p in before:
                    problems.append(f"marked reworded but the text is the same as at the start of the plan: {key!r}")

    print(f"  {nn}: added {len(added)}, rows {len(rows)}, reworded {len(reworded)}")
    for problem in problems:
        print(f"FAIL: {problem}")
    print(("FAIL" if problems else "PASS") + f" voice record of chapter {nn}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
