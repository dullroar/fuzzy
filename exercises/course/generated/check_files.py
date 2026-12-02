#!/usr/bin/env python3
"""Check the generated-SQL course files against their lesson cases.

Run me when: you change a file in Course/ named in cases.json, or a case in cases.json.

    python3 exercises/course/generated/check_files.py

The checks:

1. Each course file runs from empty state, statement by statement, with no error. File 17c needs
   file 17a first (it fills the tables that 17a makes).
2. The SQL of every case is in its course file word for word (the check ignores white space).
3. The files with generated output (17a, 17b, 17c) are what the generator queries write now.
4. A student lab file has no solution in it.
5. The solutions read their input. A new JSON text changes the JSON solution. A new column changes
   the generated SELECT. An edited CSV gives an edited INSERT, and the generated INSERTs rebuild the table.
6. The two generated rows of the student lab solution, put together, run and give 10 rows.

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
CREATES = "Course/17a-Code-Generated-CREATEs.sql"
SELECTS = "Course/17b-Code-Generated-SELECTs-For-Generating-INSERTs.sql"
INSERTS = "Course/17c-Code-Generated-INSERTs.sql"
GENERATOR = "Course/17-Code-SQL-Generating-SQL.sql"
NEEDS = {INSERTS: [CREATES]}
STUDENT_LABS = [
    "Course/Lab-Files-For-Students/16a-Lab-JSON.sql",
    "Course/Lab-Files-For-Students/17d-Lab-Generating SQL.sql",
]
JSON_SOLUTION = "Course/Lab-Solutions/16b-Lab-JSON-Solutions.sql"
SQL_SOLUTION = "Course/Lab-Solutions/17e-Lab-Generating SQL Solutions.sql"


def squash(text):
    return re.sub(r"\s+", " ", text).strip()


def read(path):
    with open(os.path.join(REPO, path), encoding="utf-8") as f:
        return f.read()


def statements(con, path):
    """The statements of a file, with the comment lines before each one removed."""
    result = []
    for s in con.extract_statements(read(path)):
        lines = s.query.strip().split("\n")
        while lines and (lines[0].lstrip().startswith("--") or not lines[0].strip()):
            lines.pop(0)
        result.append("\n".join(lines))
    return result


def run_file(con, path):
    """Run a course file. A `.read` line reads the file it names, as the DuckDB program does."""
    text = read(path)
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
            con.execute(read(body))
            count += 1
            continue
        for statement in con.extract_statements(body):
            con.execute(statement.query)
            count += 1
    return count


def fresh(data_dir=None):
    con = duckdb.connect()
    if data_dir:
        con.execute("SET VARIABLE data_dir = ?", [data_dir.replace("\\", "/")])
    run_file(con, SETUP_FILE)
    return con


def column(rows):
    return [r[0] for r in rows]


def main():
    with open(CASES, encoding="utf-8") as f:
        data = json.load(f)
    problems = []
    os.chdir(REPO)

    files = []
    for case in data["cases"]:
        if case["file"] not in files:
            files.append(case["file"])

    # 1. Every file runs from empty state.
    for path in files:
        con = fresh()
        try:
            for need in NEEDS.get(path, []):
                run_file(con, need)
            n = run_file(con, path)
            print(f"ok    runs: {path} ({n} statements)")
        except Exception as err:
            problems.append(f"{path}: {type(err).__name__}: {err}")

    # 2. Case SQL is in the course file.
    text = {p: squash(read(p)) for p in files}
    for case in data["cases"]:
        sql = squash("\n".join(case["sql"]) if isinstance(case["sql"], list) else case["sql"])
        if sql not in text[case["file"]]:
            problems.append(f"{case['id']}: its SQL is not in {case['file']}")
    print("ok    every case is in its course file")

    # 3. The files of generated output are what the generators write now.
    con = fresh()
    generators = statements(con, GENERATOR)
    created = column(con.execute(generators[1]).fetchall())
    expected = [s for s in statements(con, CREATES) if s.startswith("CREATE OR REPLACE TABLE")]
    if [squash(s) for s in created] != [squash(s) for s in expected]:
        problems.append(f"{CREATES} is not the output of the second query in {GENERATOR}")
    selects = column(con.execute(generators[2]).fetchall())
    expected = statements(con, SELECTS)
    if [squash(s) for s in selects] != [squash(s) for s in expected]:
        problems.append(f"{SELECTS} is not the output of the third query in {GENERATOR}")
    inserts = column(con.execute(selects[0]).fetchall())
    expected = [s for s in statements(con, INSERTS) if s.startswith("INSERT")]
    if [squash(s) for s in inserts] != [squash(s) for s in expected]:
        problems.append(f"{INSERTS} is not the output of the first query in {SELECTS}")
    print("ok    files 17a, 17b and 17c are the output of the generators")

    # 4. A student lab has no solution.
    for path in STUDENT_LABS:
        body = read(path)
        if re.search(r'AS "MiddleName"|^\s*GeneratedOrderBy|^-- SOLUTION|FirstTableColumns', body, re.M):
            problems.append(f"{path} seems to have a solution in it")
    print("ok    student labs have no solution")

    # 5a. A new JSON text changes the JSON solution.
    json_sql = statements(con, JSON_SOLUTION)[-1]
    before = con.execute(json_sql).fetchall()
    con.execute("""CREATE OR REPLACE TABLE course.JSONDemo AS
        SELECT '{"customer": {"lastName": "Quimby", "firstName": "Ada", "middleName": "Q"}}' AS "ImportLine" """)
    after = con.execute(json_sql).fetchall()
    if after != [("Quimby", "Ada", "Q")] or before == after:
        problems.append(f"{JSON_SOLUTION}: a new JSON text did not change the answer: {after}")
    else:
        print("ok    a new JSON text changes the JSON solution")

    # 5b. A new column changes the generated SELECT and ORDER BY of the lab solution.
    con = fresh()
    sql_solution = statements(con, SQL_SOLUTION)[-1]
    before = column(con.execute(sql_solution).fetchall())
    con.execute('ALTER TABLE course.Customer ADD COLUMN "Nickname" VARCHAR')
    con.execute('ALTER TABLE course.Customer RENAME COLUMN "LastName" TO "Surname"')
    after = column(con.execute(sql_solution).fetchall())
    if after[0] == before[0] or 'ORDER BY "Surname", "FirstName"' not in after[1]:
        problems.append(f"{SQL_SOLUTION}: a changed catalog did not change the generated text: {after}")
    else:
        print("ok    a changed catalog changes the generated SQL of the lab solution")

    # 6. The two generated rows, put together, run and give 10 rows.
    con = fresh()
    complete = "".join(column(con.execute(sql_solution).fetchall()))
    rows = con.execute(complete).fetchall()
    if len(rows) != 10:
        problems.append(f"the generated query gave {len(rows)} rows, not 10: {complete}")
    else:
        print("ok    the generated query of the lab solution runs and gives 10 rows")

    # 5c. An edited CSV gives an edited INSERT, and the generated INSERTs rebuild the table.
    scratch = tempfile.mkdtemp(prefix="fuzzy generated ")
    try:
        copy = os.path.join(scratch, "my data")
        shutil.copytree(os.path.join(REPO, "data"), copy)
        csv_path = os.path.join(copy, "course_customers.csv")
        with open(csv_path, encoding="utf-8", newline="") as f:
            rows_text = f.read()
        edited = rows_text.replace("Smith,Jon,2345 Broadway Ave", "Smith,Jon,2345 Broadway Ave O'Hara")
        if edited == rows_text:
            problems.append("the Jon Smith row was not found in data/course_customers.csv")
        with open(csv_path, "w", encoding="utf-8", newline="") as f:
            f.write(edited)
        con = fresh(copy)
        generators = statements(con, GENERATOR)
        selects = column(con.execute(generators[2]).fetchall())
        run_file(con, CREATES)
        statements_out = column(con.execute(selects[0]).fetchall())
        if not any("O''Hara" in s for s in statements_out):
            problems.append("an edited CSV did not change the generated INSERT")
        for s in statements_out:
            con.execute(s)
        missing = con.execute("SELECT * FROM course.Customer EXCEPT SELECT * FROM backup.Customer").fetchall()
        if missing:
            problems.append(f"the generated INSERTs did not rebuild the table: {missing}")
        else:
            print("ok    an edited CSV changes the INSERTs, and they rebuild the table")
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
