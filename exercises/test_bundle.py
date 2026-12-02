#!/usr/bin/env python3
"""Prove that Course/Lab-Files-For-Students.zip runs on its own.

Run me when: you change the student archive, a student lab, a setup script or a CSV file in data/.

    python3 exercises/test_bundle.py

The test unzips the archive to a temporary folder. It runs a container (the image tag that
`container.py build` prints) with only that folder mounted at /student, not the repository, and uses it
as the working directory. In it, each student lab file runs after the setup script, with DuckDB in
"bail" mode: the first error stops the file and fails the test. (No lab has a live query that must fail:
an intended error is in a comment.) The test also proves that no solution, answer, case or
truth file is in the archive or in the unzipped folder.

The exit code is 0 when all checks pass and 1 when one fails.
"""
import os
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import check_book  # noqa: E402
import container  # noqa: E402

LAB_GLOB_DIR = "Course/Lab-Files-For-Students"

# Run in the container, in /student. One duckdb process for each lab file. "ok name" or "FAIL name" lines.
SCRIPT = r'''
set -u
cd /student
status=0
for f in Course/Lab-Files-For-Students/[0-9]*.sql; do
    printf '.bail on\n.read Course/Lab-Files-For-Students/00-Setup-Scripts.sql\n.read "%s"\n' "$f" \
        | duckdb >/dev/null 2>/tmp/lab.err
    code=$?
    if [ "$code" -ne 0 ] || grep -qiE '(Error|Exception):' /tmp/lab.err; then
        echo "FAIL $f"
        sed 's/^/    /' /tmp/lab.err
        status=1
    else
        echo "ok   $f"
    fi
done
exit $status
'''


def check_archive_names(z):
    problems = []
    names = [i.filename for i in z.infolist() if not i.is_dir()]
    for name in names:
        if check_book.forbidden(name):
            problems.append(f"archive has the forbidden file {name}")
    for need in ("README.md", "sql/setup/01-tables.sql", "sql/setup/02-views.sql",
                 "data/capstone/incoming.csv", "data/capstone/README.md"):
        if need not in names:
            problems.append(f"archive lacks {need}")
    for f in check_book.CANONICAL_CSV:
        if f"data/{f}" not in names:
            problems.append(f"archive lacks data/{f}")
    return problems


def check_folder(folder):
    """No forbidden file in the unzipped folder, whatever its place."""
    problems = []
    for top, _dirs, files in os.walk(folder):
        for f in files:
            rel = os.path.relpath(os.path.join(top, f), folder).replace(os.sep, "/")
            if check_book.forbidden(rel):
                problems.append(f"unzipped folder has the forbidden file {rel}")
    return problems


def run_labs(folder):
    tag = container.build("exercises", quiet=True)
    cmd = ["docker", "run", "--rm", "--network", "none"]
    if hasattr(os, "getuid") and os.getuid() != 0:
        cmd += ["--user", f"{os.getuid()}:{os.getgid()}"]
    cmd += ["--mount", f"type=bind,src={folder},dst=/student,readonly", tag, "sh", "-c", SCRIPT]
    result = subprocess.run(cmd, capture_output=True, text=True)
    sys.stdout.write(result.stdout)
    if result.returncode != 0:
        sys.stderr.write(result.stderr)
        return [f"the labs did not all run in the container (exit code {result.returncode})"]
    return []


def main():
    problems = []
    if not os.path.isfile(check_book.ZIP_PATH):
        print("FAIL the archive is missing (run exercises/check_book.py --rebuild-zip)")
        return 1
    with tempfile.TemporaryDirectory(prefix="bundle-") as tmp:
        folder = os.path.join(tmp, "student")
        os.mkdir(folder)
        with zipfile.ZipFile(check_book.ZIP_PATH) as z:
            problems += check_archive_names(z)
            z.extractall(folder)
        os.chmod(folder, 0o755)
        problems += check_folder(folder)
        students = sorted(f for f in os.listdir(os.path.join(folder, LAB_GLOB_DIR)) if f.endswith(".sql"))
        for f in sorted(os.listdir(check_book.STUDENT_DIR)):
            if f.endswith(".sql") and f not in students:
                problems.append(f"student lab {f} is not in the unzipped folder")
        if not problems:
            problems += run_labs(folder)
    for p in problems:
        print("FAIL", p)
    print("bundle test:", "FAILED" if problems else "all labs ran from the unzipped folder alone")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
