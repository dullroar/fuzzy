#!/usr/bin/env python3
"""Read the baseline: the original text of the book before the DuckDB edition.

Run me when: a check needs the original book text, or exercises/baseline/ changes.

The checks used to read the original text from an old Git commit. Git history is not part of the
release, so a committed snapshot in exercises/baseline/ replaces it. This module is the only reader
of the snapshot. It uses the standard library only. Running it prints a short summary.

    read(path)        bytes of a baseline file whose contents the snapshot keeps
    paths()           the full file list of the baseline tree (files.txt)
    has(path)         whether read(path) works
    notebook(path)    the parsed baseline notebook (cells keep type, source and attachment names)
    toc()             the baseline _toc.yml as text
    zip_members()     the member names of Course/Lab-Files-For-Students.zip
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "baseline")

ZIP_PATH = "Course/Lab-Files-For-Students.zip"
_FILES = {  # baseline path -> file in the snapshot, for files kept as they were
    "_toc.yml": "_toc.yml",
    "Course/00-Setup-Scripts.sql": "00-Setup-Scripts.sql",
}


def _snapshot_file(path):
    if path in _FILES:
        return os.path.join(ROOT, _FILES[path])
    if path.endswith(".ipynb") and "/" not in path:
        return os.path.join(ROOT, "notebooks", path)
    return None


def paths():
    """The full file list of the baseline tree, in the order of `git ls-tree -r --name-only`."""
    with open(os.path.join(ROOT, "files.txt"), encoding="utf-8") as f:
        return f.read().splitlines()


def has(path):
    target = _snapshot_file(path)
    return target is not None and os.path.isfile(target)


def read(path):
    """The bytes of a baseline file. Raise FileNotFoundError when the snapshot does not keep it."""
    target = _snapshot_file(path)
    if target is None or not os.path.isfile(target):
        raise FileNotFoundError(f"the baseline snapshot does not keep the contents of {path}")
    with open(target, "rb") as f:
        return f.read()


def notebook(path):
    return json.loads(read(path).decode("utf-8"))


def toc():
    return read("_toc.yml").decode("utf-8")


def zip_members():
    with open(os.path.join(ROOT, "lab-files-zip-members.txt"), encoding="utf-8") as f:
        return f.read().splitlines()


if __name__ == "__main__":
    listed = paths()
    notebooks = [p for p in listed if has(p) and p.endswith(".ipynb")]
    print(f"baseline: {len(listed)} files listed, {len(notebooks)} notebooks, "
          f"{len(zip_members())} zip members")
    sys.exit(0)
