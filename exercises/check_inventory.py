#!/usr/bin/env python3
"""Check exercises/inventory.tsv against the book baseline.

Run me when: the inventory changes, or before a step reports inventory coverage.

The checker reads the baseline snapshot (exercises/baseline/, through baseline.py). It does not read the inventory
to decide what exists. It lists the baseline notebooks, cells, fenced blocks,
figures, attachments, course files, setup files and images by itself. It then
fails on:

* a baseline item that has no inventory row (missing coverage),
* a baseline item that has more than one row (ambiguous),
* an ID used twice,
* a row that has no owner, two owners, or an owner that is not a plan step,
* a Course file whose owner is not a step that lists the file in `touches`.

It then removes rows in memory and proves that each removal is caught.
"""
import csv
import io
import json
import os
import re
import sys

import baseline

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
INVENTORY = os.path.join(HERE, "inventory.tsv")
STEPS = os.path.join(REPO, "plans", "csv-duckdb", "steps")
if not os.path.isdir(STEPS):  # the finished plan is in the archive
    STEPS = os.path.join(REPO, "plans", "archive", "csv-duckdb", "steps")
COLUMNS = ["id", "kind", "source", "position", "lesson", "data_objects", "dialect", "output_kind",
           "observable", "role", "owner", "maps_to", "notes"]


def baseline_files():
    return baseline.paths()


def step_ids_and_touches():
    ids, touches = set(), {}
    for name in sorted(os.listdir(STEPS)):
        if not name.endswith(".md"):
            continue
        text = open(os.path.join(STEPS, name), encoding="utf-8").read()
        front = text.split("---")[1]
        sid = re.search(r"^id:\s*(\S+)", front, re.M).group(1)
        ids.add(sid)
        block = re.search(r"^touches:\n((?:\s+-.*\n)+)", front, re.M)
        touches[sid] = [l.strip()[2:].strip() for l in block.group(1).splitlines()] if block else []
    return ids, touches


def expected_items():
    """Return a dict of (source, position) -> description, from the baseline only."""
    items = {}
    toc = baseline.toc()
    notebooks = re.findall(r"- file: (\S+)", toc)
    if len(notebooks) != 15:
        raise SystemExit(f"baseline _toc.yml lists {len(notebooks)} chapters, expected 15")
    for order, name in enumerate(notebooks, 1):
        path = name + ".ipynb"
        items[(path, str(order))] = "notebook in toc order"
        nb = baseline.notebook(path)
        for i, cell in enumerate(nb["cells"]):
            src = "".join(cell["source"])
            if cell.get("attachments"):
                for a in sorted(cell["attachments"]):
                    items[(path, f"cell {i} attachment {a}")] = "attachment"
            if cell["cell_type"] == "code":
                items[(path, f"cell {i}")] = "code cell"
            else:
                n = len(re.findall(r"```[ \t]*[\w{}-]*[^\n]*\n.*?```", src, re.S))
                for b in range(1, n + 1):
                    items[(path, f"cell {i} block {b}")] = "fenced block"
                figs = (re.findall(r":::\{figure\}\s*\S+", src) + re.findall(r"!\[[^\]]*\]\([^)]+\)", src)
                        + re.findall(r"<img[^>]*src=", src))
                for f in range(1, len(figs) + 1):
                    items[(path, f"cell {i} figure {f}")] = "figure"
    for p in baseline_files():
        if p.startswith(("Course/", "Setup/")) or re.match(r"^[^/]+\.(png|jpg|jpeg|ico|gif|svg)$", p):
            items[(p, "file")] = "tracked file"
    for n in baseline.zip_members():
        items[("Course/Lab-Files-For-Students.zip", n)] = "zip member"
    return items


def load_rows(text):
    reader = csv.DictReader(io.StringIO(text), delimiter="\t", quoting=csv.QUOTE_NONE)
    if reader.fieldnames != COLUMNS:
        raise SystemExit(f"inventory header is {reader.fieldnames}, expected {COLUMNS}")
    return list(reader)


def problems(rows, expected, step_ids, touches):
    errs = []
    seen_ids = {}
    for r in rows:
        if r["id"] in seen_ids:
            errs.append(f"duplicate ID {r['id']}")
        seen_ids[r["id"]] = True
        if not r["id"] or not r["kind"] or not r["role"]:
            errs.append(f"row {r['id'] or '?'} lacks id, kind or role")
        owner = r["owner"]
        if not owner:
            errs.append(f"{r['id']}: no owner")
        elif re.search(r"[;,\s/|]", owner):
            errs.append(f"{r['id']}: ambiguous owner {owner!r}")
        elif owner not in step_ids:
            errs.append(f"{r['id']}: owner {owner!r} is not a plan step")
    count = {}
    for r in rows:
        if r["kind"] == "hypothesis":
            if r["role"] != "unreproduced-hypothesis":
                errs.append(f"{r['id']}: a hypothesis must keep the role unreproduced-hypothesis")
            continue
        key = (r["source"], r["position"])
        count[key] = count.get(key, 0) + 1
    for key, what in expected.items():
        n = count.get(key, 0)
        if n == 0:
            errs.append(f"missing coverage: {what} {key[0]} [{key[1]}]")
        elif n > 1:
            errs.append(f"ambiguous: {n} rows for {what} {key[0]} [{key[1]}]")
    for key in count:
        if key not in expected:
            errs.append(f"row without baseline item: {key[0]} [{key[1]}]")
    # Course files must belong to a step that lists them.
    for r in rows:
        if r["kind"].startswith("course-") and r["source"].startswith("Course/") and r["position"] == "file":
            listing = [s for s, t in touches.items() if r["source"] in t]
            if listing and r["owner"] not in listing:
                errs.append(f"{r['id']}: owner {r['owner']} does not list the file; steps listing it: {listing}")
            if not listing and r["kind"] in ("course-lesson", "course-student", "course-solution"):
                errs.append(f"{r['id']}: no step lists this course file")
    # ordering of the notebooks in the inventory
    nbs = [(int(r["position"]), r["source"]) for r in rows if r["kind"] == "notebook"]
    exp = sorted((p, s) for (s, p), w in expected.items() if w == "notebook in toc order" for p in [int(p)])
    if sorted(nbs) != exp:
        errs.append("notebook rows do not match the baseline _toc.yml order")
    return errs


def self_test(rows, expected, step_ids, touches):
    """Remove one row of each class and confirm the checker fails."""
    failures = []
    picked = {}
    for idx, r in enumerate(rows):
        picked.setdefault((r["kind"]), idx)
    for kind, idx in sorted(picked.items()):
        if kind == "hypothesis":
            continue
        trimmed = rows[:idx] + rows[idx + 1:]
        if not problems(trimmed, expected, step_ids, touches):
            failures.append(f"removing a {kind} row was not detected")
    dup = rows + [dict(rows[0])]
    if not any("duplicate ID" in e for e in problems(dup, expected, step_ids, touches)):
        failures.append("a duplicate ID was not detected")
    twice = [dict(r) for r in rows]
    twice[1]["owner"] = "05-chapter-00;06-chapter-01"
    if not any("ambiguous owner" in e for e in problems(twice, expected, step_ids, touches)):
        failures.append("an ambiguous owner was not detected")
    return failures


def main():
    text = open(INVENTORY, encoding="utf-8").read()
    rows = load_rows(text)
    expected = expected_items()
    step_ids, touches = step_ids_and_touches()
    errs = problems(rows, expected, step_ids, touches)
    if errs:
        print(f"FAIL: {len(errs)} problem(s)")
        for e in errs[:40]:
            print("  " + e)
        if len(errs) > 40:
            print(f"  ... {len(errs) - 40} more")
        return 1
    bad = self_test(rows, expected, step_ids, touches)
    if bad:
        print("FAIL: the checker did not catch a deliberate fault")
        for b in bad:
            print("  " + b)
        return 1
    kinds = {}
    for r in rows:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    print(f"OK: {len(expected)} baseline items covered by {len(rows)} rows "
          f"({len(rows) - len(expected)} extra hypothesis rows); self-test caught every removed row")
    print("  " + ", ".join(f"{k}={v}" for k, v in sorted(kinds.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
