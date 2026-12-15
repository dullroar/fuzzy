#!/usr/bin/env python3
"""Check that the full level of test-levels.toml matches the commands of the CI workflow.

Run me when: you change test-levels.toml or .github/workflows/exercises.yml.

Known differences between the workflow and the full level:
1. Pip install commands set up the hosted runner. The full level has no setup.
2. The native jobs run `python exercises/<script>` on the host. The full level runs the same script
   in the course container, because the host python has no duckdb or nbformat.
3. The workflow repeats a command in more than one job. The full level lists it once.
"""
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTAINER = "python3 exercises/container.py exec -- python3 exercises/"


def workflow_commands(text):
    """Return the commands of the single-line `run:` steps of a workflow text."""
    found = []
    for line in text.splitlines():
        match = re.match(r"^\s*(?:-\s+)?run:\s*(\S.*?)\s*$", line)
        if match:
            found.append(" ".join(match.group(1).split()))
    return found


def comparable(commands):
    """Apply the known differences, then return the set of commands."""
    result = set()
    for command in commands:
        if re.match(r"^python -m pip install\b", command):
            continue
        host = re.match(r"^python exercises/(\S.*)$", command)
        if host:
            command = CONTAINER + host.group(1)
        result.add(command)
    return result


def compare(declaration, workflow_text):
    """Return a list of problems. The list is empty when the full level matches the workflow."""
    problems = []
    level = declaration.get("levels", {}).get("full")
    if not isinstance(level, dict):
        return ["levels.full is missing"]
    commands = level.get("commands")
    if not isinstance(commands, list) or not commands:
        return ["levels.full.commands is missing or empty"]
    if "ci_workflow" not in level:
        return []
    ci_only = set(level.get("ci_only", []))
    declared = {" ".join(c.split()) for c in commands}
    expected = comparable(workflow_commands(workflow_text)) - ci_only
    for command in sorted(expected - declared):
        problems.append(f"in the workflow, not in the full level: {command}")
    for command in sorted(declared - expected):
        problems.append(f"in the full level, not in the workflow: {command}")
    return problems


def main():
    declaration = tomllib.loads((ROOT / "test-levels.toml").read_text(encoding="utf-8"))
    workflow = declaration["levels"]["full"]["ci_workflow"]
    text = (ROOT / workflow).read_text(encoding="utf-8")

    problems = compare(declaration, text)
    for problem in problems:
        print(f"FAIL {problem}")
    if problems:
        return 1

    # A changed copy in memory must be found.
    commands = declaration["levels"]["full"]["commands"]
    changed = {"levels": {"full": {**declaration["levels"]["full"], "commands": commands[:-1]}}}
    assert compare(changed, text), "a removed command was not found"
    changed["levels"]["full"]["commands"] = commands[:-1] + [commands[-1] + " --x"]
    assert compare(changed, text), "a changed command was not found"
    changed["levels"]["full"]["commands"] = commands + ["python3 extra.py"]
    assert compare(changed, text), "an added command was not found"
    assert compare(declaration, text + "\n      - run: python3 extra.py\n"), "a new workflow command was not found"
    assert compare({"levels": {}}, text), "a missing full level was not found"

    print(f"ok: {len(commands)} commands match {workflow}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
