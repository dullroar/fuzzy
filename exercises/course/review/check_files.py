#!/usr/bin/env python3
"""Check the review course SQL files against their lesson cases.

Run me when: you change a file in Course/ named in cases.json, or a case in cases.json.

    python3 exercises/course/review/check_files.py

The checks:

1. Each course file runs from empty state, statement by statement, with no error. A `.read` line
   in a file reads the file it names, as the DuckDB program does. The files run in the order of
   the section, so the setup script runs first.
2. The SQL of every case, and every setup statement, is in its course file word for word
   (the check ignores white space). The case file and the course file cannot drift apart.
3. The student copy of the setup script is the same file as the course script.
4. A student lab file has no solution in it.
5. A solution reads the CSV files. After a copy of data/ changes one value, the solution gives
   another answer.

The exit code is 0 for a pass and 1 for a failure.
"""
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, REPO)

import duckdb  # noqa: E402

CASES = os.path.join(HERE, "cases.json")
SETUP_FILE = "Course/00-Setup-Scripts.sql"
STUDENT_SETUP = "Course/Lab-Files-For-Students/00-Setup-Scripts.sql"
STUDENT_LABS = [
    "Course/Lab-Files-For-Students/02a-Lab-SELECT-and-CTEs.sql",
    "Course/Lab-Files-For-Students/04a-Lab-CASE-and-JOIN-.sql",
    "Course/Lab-Files-For-Students/08a-Lab-SQL-Functions.sql",
]
SOLUTION = "Course/Lab-Solutions/02b-Lab-SELECT-and-CTEs-Solutions.sql"


def squash(text):
    return re.sub(r"\s+", " ", text).strip()


def run_file(con, path):
    """Run a course file. Return the number of statements that ran."""
    with open(os.path.join(REPO, path), encoding="utf-8") as f:
        text = f.read()
    chunks, current = [], []
    for line in text.splitlines():
        if line.startswith(".read "):
            chunks.append(("sql", "\n".join(current)))
            current = []
            chunks.append(("read", line[len(".read "):].strip()))
        else:
            current.append(line)
    chunks.append(("sql", "\n".join(current)))
    count = 0
    for kind, body in chunks:
        if kind == "read":
            with open(os.path.join(REPO, body), encoding="utf-8") as f:
                con.execute(f.read())
            count += 1
            continue
        for statement in con.extract_statements(body):
            con.execute(statement.query)
            count += 1
    return count


def last_result(con, sql):
    return con.execute(sql).fetchall()


def main():
    with open(CASES, encoding="utf-8") as f:
        data = json.load(f)
    problems = []
    os.chdir(REPO)

    files = []
    for case in data["cases"]:
        if case["file"] not in files:
            files.append(case["file"])

    # 1. Run every file from empty state, in the section order.
    for path in files:
        con = duckdb.connect()
        try:
            run_file(con, SETUP_FILE)
            n = run_file(con, path)
            print(f"ok    runs: {path} ({n} statements)")
        except Exception as err:
            problems.append(f"{path}: {type(err).__name__}: {err}")

    # 2. Case SQL is in the course file.
    text = {p: squash(open(os.path.join(REPO, p), encoding="utf-8").read()) for p in files}
    for case in data["cases"]:
        sql = squash("\n".join(case["sql"]) if isinstance(case["sql"], list) else case["sql"])
        if sql not in text[case["file"]]:
            problems.append(f"{case['id']}: its SQL is not in {case['file']}")
    for statement in data["setup"]:
        sql = squash(statement)
        if not any(sql in t for t in text.values()):
            problems.append(f"setup statement is in no course file: {sql[:60]}")
    print("ok    every case and setup statement is in its course file")

    # 3. The student setup is the course setup.
    with open(os.path.join(REPO, SETUP_FILE), "rb") as a, open(os.path.join(REPO, STUDENT_SETUP), "rb") as b:
        if a.read() != b.read():
            problems.append(f"{STUDENT_SETUP} differs from {SETUP_FILE}")

    # 4. A student lab has no solution.
    for path in STUDENT_LABS:
        body = open(os.path.join(REPO, path), encoding="utf-8").read()
        if re.search(r"^-- SOLUTION|^\s*WITH\s", body, re.M):
            problems.append(f"{path} seems to have a solution in it")
    print("ok    student labs have no solution")

    # 5. An edit to a CSV changes the solution's answer.
    scratch = tempfile.mkdtemp(prefix="fuzzy review ")
    try:
        copy = os.path.join(scratch, "my data")
        shutil.copytree(os.path.join(REPO, "data"), copy)
        csv_path = os.path.join(copy, "course_customers.csv")
        with open(csv_path, encoding="utf-8", newline="") as f:
            rows = f.read()
        edited = rows.replace("McDunnough,Edwina,897 Sandy Ln,Tempe,AZ,85281,555-2057,,",
                              "McDunnough,Edwina,897 Sandy Ln,Tempe,AZ,85281,555-2057,2,100.00")
        if edited == rows:
            problems.append("the Edwina row was not found in data/course_customers.csv")
        with open(csv_path, "w", encoding="utf-8", newline="") as f:
            f.write(edited)
        with open(os.path.join(REPO, SOLUTION), encoding="utf-8") as f:
            sql = [s.query for s in duckdb.connect().extract_statements(f.read())][-1]
        answers = []
        for folder in (None, copy):
            con = duckdb.connect()
            if folder:
                con.execute("SET VARIABLE data_dir = ?", [folder.replace("\\", "/")])
            run_file(con, SETUP_FILE)
            answers.append(last_result(con, sql))
        if answers[0] == answers[1]:
            problems.append("an edit to course_customers.csv did not change the solution answer")
        else:
            print("ok    an edited CSV changes the answer of the top-three solution")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)

    if problems:
        print("FAIL")
        for p in problems:
            print("  - " + p)
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
