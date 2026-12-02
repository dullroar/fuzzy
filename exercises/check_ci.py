#!/usr/bin/env python3
"""Check the CI workflow .github/workflows/exercises.yml (text checks, standard library only).

Run me when: I change .github/workflows/exercises.yml or the DuckDB pin in docker/requirements.txt.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github" / "workflows" / "exercises.yml"
REQUIREMENTS = ROOT / "docker" / "requirements.txt"

SYSTEMS = ["ubuntu-latest", "macos-latest", "windows-latest"]
COMMANDS = [
    "python exercises/test_load.py",
    "python exercises/test_runner.py",
    "python exercises/run.py --all",
    "python3 exercises/test_container.py",
    "python3 exercises/container.py exec -- python3 exercises/run.py --all",
    "exercises/env/requirements-notebook.txt",
]


def main():
    problems = []
    if not WORKFLOW.is_file():
        print(f"FAIL: missing {WORKFLOW.relative_to(ROOT)}")
        return 1
    text = WORKFLOW.read_text(encoding="utf-8")
    lines = text.splitlines()

    matrix = re.search(r"^\s*os:\s*\[(.*?)\]", text, re.M)
    listed = [s.strip() for s in matrix.group(1).split(",")] if matrix else []
    for system in SYSTEMS:
        if system not in listed:
            problems.append(f"system missing from the matrix: {system}")

    for command in COMMANDS:
        if command not in text:
            problems.append(f"command missing: {command}")

    for number, line in enumerate(lines, 1):
        match = re.match(r"\s*-?\s*uses:\s*(\S+)", line)
        if match and not match.group(1).startswith("./"):
            if not re.fullmatch(r"[^@\s]+@[0-9a-f]{40}", match.group(1)):
                problems.append(f"line {number}: action not pinned to a 40-character SHA: {match.group(1)}")
            elif "#" not in line:
                problems.append(f"line {number}: no version comment on pinned action")

    permissions = [i for i, line in enumerate(lines) if re.match(r"\s*permissions\s*:", line)]
    if not permissions:
        problems.append("no permissions block")
    for i in permissions:
        line = lines[i]
        if re.match(r"\s*permissions\s*:\s*\S", line):
            problems.append(f"line {i + 1}: permissions must be a block with contents: read only")
            continue
        indent = len(line) - len(line.lstrip())
        entries = []
        for follow in lines[i + 1:]:
            if not follow.strip() or follow.strip().startswith("#"):
                continue
            if len(follow) - len(follow.lstrip()) <= indent:
                break
            entries.append(follow.strip())
        if entries != ["contents: read"]:
            problems.append(f"line {i + 1}: permissions wider than 'contents: read': {entries}")

    pin = re.search(r"^duckdb==(\S+)$", REQUIREMENTS.read_text(encoding="utf-8"), re.M)
    if not pin:
        problems.append("no duckdb pin in docker/requirements.txt")
    elif "grep -E '^duckdb==' docker/requirements.txt" not in text:
        found = re.findall(r"duckdb==(\S+)", text)
        if not found:
            problems.append("workflow does not pin DuckDB")
        for version in found:
            if version.strip("\"'") != pin.group(1):
                problems.append(f"DuckDB pin {version} differs from docker/requirements.txt ({pin.group(1)})")

    for key in ("pull_request", "push", "workflow_dispatch"):
        if not re.search(rf"^\s+{key}:", text, re.M):
            problems.append(f"trigger missing: {key}")

    if problems:
        for problem in problems:
            print("FAIL:", problem)
        return 1
    print("OK: CI workflow checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
