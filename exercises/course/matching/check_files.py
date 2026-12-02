#!/usr/bin/env python3
"""Check the matching course files against their lesson cases, and test the solutions on new input.

Run me when: you change a file in Course/ named in cases.json, or a case in cases.json.

    python3 exercises/course/matching/check_files.py

The checks:

1. Each course file runs from empty state, statement by statement, with no error. The one statement that
   must fail (a collation conflict, in file 12) fails.
2. The SQL of every case is in its course file word for word (the check ignores white space).
3. A student lab file has no solution in it, and each exercise has a CHECK line.
4. The CHECK lines of the labs are true for the solutions (row counts, columns, no NULL).
5. The solutions read their input. After a copy of data/ (or of a lab table) changes, a solution gives
   the answer you expect for the new input.

The exit code is 0 for a pass and 1 for a failure.
"""
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build_cases as bc  # noqa: E402

REPO = bc.REPO
FILES = dict((tag, path) for tag, path in bc.FILES)
STUDENT = [p for t, p in bc.FILES if t.startswith("A")]
SOLUTIONS = {t: p for t, p in bc.FILES if t.startswith("B")}
# Text that only a solution has. It must not be in a student file.
SOLUTION_TEXT = [
    r"^-- SOLUTION", r"regexp_replace\(Remainder", r"ClassifiedUDFs", r"EXCEPT ALL",
    r"CREATE OR REPLACE TABLE course\.SingleCollation", r"ReplaceHyphens", r"SplitStreet",
    r"TunedMatch", r"FullMatch",
]


def squash(text):
    return re.sub(r"\s+", " ", text).strip()


def fresh(data_dir=None):
    con = bc.fresh(data_dir)
    return con


def run_file(con, path):
    """Run every statement of a file. A statement after a comment with 'causes an error' must fail."""
    n = 0
    for sql, comment in bc.statements(con, path):
        try:
            con.execute(sql)
        except Exception as err:
            if "causes an error" in comment and "different collation" in str(err):
                n += 1
                continue
            raise
        else:
            if "causes an error" in comment:
                raise AssertionError("a statement that must fail has run")
        n += 1
    return n


def last(con, path, n=None):
    """The SQL of statement n of a file (the last one if n is None)."""
    found = bc.statements(con, path)
    return found[-1 if n is None else n][0]


def rows(con, sql):
    return [list(r) for r in con.execute(sql).fetchall()]


def copy_data(scratch, edits):
    """Copy data/ to a folder with a space in its name, and apply edits {file: [(old, new)]}."""
    copy = os.path.join(scratch, "my data")
    shutil.copytree(os.path.join(REPO, "data"), copy)
    for name, pairs in edits.items():
        path = os.path.join(copy, name)
        with open(path, encoding="utf-8", newline="") as f:
            text = f.read()
        for old, new in pairs:
            if old not in text:
                raise AssertionError(f"{old!r} is not in {name}")
            text = text.replace(old, new)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
    return copy


def main():
    import json
    problems = []
    os.chdir(REPO)
    with open(bc.CASES, encoding="utf-8") as f:
        data = json.load(f)

    # 1. Every file runs from empty state.
    for tag, path in bc.FILES:
        con = fresh()
        for sql in data["setup"]:
            con.execute(sql)
        try:
            n = run_file(con, path)
            print(f"ok    runs: {path} ({n} statements)")
        except Exception as err:
            problems.append(f"{path}: {type(err).__name__}: {err}")

    # 2. Case SQL is in the course file.
    text = {p: squash(bc.read(p)) for _, p in bc.FILES}
    for case in data["cases"]:
        sql = squash("\n".join(case["sql"]) if isinstance(case["sql"], list) else case["sql"])
        if sql not in text[case["file"]]:
            problems.append(f"{case['id']}: its SQL is not in {case['file']}")
    print("ok    every case is in its course file")

    # 3. A student lab has no solution, and each exercise has a CHECK line.
    for path in STUDENT:
        body = bc.read(path)
        for pattern in SOLUTION_TEXT:
            if re.search(pattern, body, re.M):
                problems.append(f"{path} seems to have a solution in it ({pattern})")
        exercises = len(re.findall(r"^-- EXERCISE \d+", body, re.M | re.I))
        checks = len(re.findall(r"^-- CHECK:", body, re.M))
        if exercises == 0 or checks < exercises:
            problems.append(f"{path}: {exercises} exercise(s) but {checks} CHECK line(s)")
    for tag, path in SOLUTIONS.items():
        body = bc.read(path)
        if len(re.findall(r"^-- CHECK:", body, re.M)) < 1:
            problems.append(f"{path} has no CHECK line")
    print("ok    student labs have no solution, and every exercise has a CHECK line")

    # 4. The CHECK lines are true for the solutions.
    con = fresh()
    for sql in data["setup"]:
        con.execute(sql)

    def solution_results(tag):
        out = []
        for sql, comment in bc.statements(con, SOLUTIONS[tag]):
            try:
                cur = con.execute(sql)
                out.append(([d[0] for d in cur.description], cur.fetchall()))
            except Exception:
                out.append(None)
        return out

    r = solution_results("B09")
    cols, got = r[1]
    if not (len(got) == 10 and cols == ["LastName", "Suffix"] and all(x[1] is not None for x in got)
            and sum(1 for x in got if x[1] != "") == 2):
        problems.append("B09 solution 1 does not meet its CHECK line")
    cols, got = r[2]
    if not (len(got) == 5 and cols == ["LastName", "Total"]
            and not any(re.search(r"[.,]| (Jr|Sr)$", x[0]) for x in got)):
        problems.append("B09 solution 2 does not meet its CHECK line")
    r = solution_results("B10")
    cols, got = r[1]
    errors = [x for x in got if x[4]]
    if not (len(got) == 10 and len(errors) == 1 and errors[0][1:4] == (None, None, None)
            and all(x[3] in ("Ave", "Ln", "St", "Way") for x in got if not x[4])):
        problems.append("B10 solution does not meet its CHECK line")
    r = solution_results("B11")
    cols, got = r[2]
    if not (len(got) == 7 and cols[:3] == ["AreaCode", "Exchange", "Number"]
            and len({x[:3] for x in got}) == 1 and sum(1 for x in got if x[3] == "") == 4):
        problems.append("B11 solution does not meet its CHECK line")
    r = solution_results("B12")
    cols, got = r[6]
    if not (len(got) == 1 and len(cols) == 3 and all(v == "Equal!" for v in got[0])):
        problems.append("B12 solution (one collation) does not meet its CHECK line")
    cols, got = r[7]
    if not all(v == "Not Equal!" for v in got[0]):
        problems.append("B12 solution (binary) does not give Not Equal! for each pair")
    r = solution_results("B13")
    cols, got = r[0]
    if not (len(got) == 10 and len(cols) == 8
            and not any(x[5] is None or x[6] is None or x[7] is None for x in got)):
        problems.append("B13 reference query does not meet its CHECK line")
    r = solution_results("B14")
    cols, got = r[2]
    kinds = {x[1] for x in got}
    if not (len(got) == 29 and cols == ["UserDefinedField", "Classification"] and None not in kinds
            and {"Boolean", "Datetime", "Code?", "Unknown"} <= kinds
            and {"Integer", "Decimal", "Scientific Notation", "Year?"} <= kinds):
        problems.append("B14 solution 1 does not meet its CHECK line")
    cols, got = r[3]
    if not (cols == ["Classification", "Total"] and sum(x[1] for x in got) == 29):
        problems.append("B14 solution 2 does not meet its CHECK line")
    r = solution_results("B15")
    if not (len(r[3][1]) == 10 and len(r[4][1]) == 0):
        problems.append("B15 solution does not meet its CHECK line")
    print("ok    the CHECK lines are true for the solutions")

    # 5a. A new CSV changes the answer of the names solution.
    scratch = tempfile.mkdtemp(prefix="fuzzy matching ")
    try:
        copy = copy_data(scratch, {"course_customers.csv": [("Smith-Jones,Jason", "Jones,Jason")]})
        con = fresh(copy)
        got = rows(con, last(con, SOLUTIONS["B09"]))
        if got != [["McDunnough", 4], ["Jones", 2], ["Smith", 2], ["Jim", 1], ["Smith Jones", 1]]:
            problems.append(f"B09: an edited CSV gave {got}")
        else:
            print("ok    an edited CSV changes the names solution")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)

    # 5b. New streets change the addresses solution. 'Nineteen Stone Ave' keeps its words ('Stone' is not 'St1').
    scratch = tempfile.mkdtemp(prefix="fuzzy matching ")
    try:
        copy = copy_data(scratch, {"course_customers.csv": [("123 Main St", "Three Oak Street"),
                                                              ("Box 11, Rural Route HH", "Nineteen Stone Ave")]})
        con = fresh(copy)
        got = {x[0]: x[1:] for x in rows(con, last(con, SOLUTIONS["B10"]))}
        want_a = [3, "Oak", "St", ""]
        want_b = [None, None, None, "Invalid street number."]  # the type is NULL too: the address did not convert
        if got.get("Three Oak Street") != want_a or got.get("Nineteen Stone Ave") != want_b:
            problems.append(f"B10: edited streets gave {got.get('Three Oak Street')} and {got.get('Nineteen Stone Ave')}")
        else:
            print("ok    edited streets change the addresses solution (a word inside a word stays)")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)

    # 5c. The reference query of the data quality lab reads the CSV: a short phone becomes ''.
    scratch = tempfile.mkdtemp(prefix="fuzzy matching ")
    try:
        copy = copy_data(scratch, {"course_customers.csv": [("212-555-5648", "555-5648")]})
        con = fresh(copy)
        got = rows(con, last(con, SOLUTIONS["B13"]))
        jon = [x for x in got if x[2] == "Jon"]
        if not jon or jon[0][7] != "":
            problems.append(f"B13: an edited CSV gave {jon}")
        else:
            print("ok    an edited CSV changes the data quality reference query")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)

    # 5d. The tuned match of the scoring lab, and its proof, on data with a customer that differs only in City.
    scratch = tempfile.mkdtemp(prefix="fuzzy matching ")
    try:
        copy = copy_data(scratch, {})
        csv_path = os.path.join(copy, "course_customers.csv")
        with open(csv_path, encoding="utf-8", newline="") as f:
            lines = f.read().splitlines(keepends=True)
        jon = [ln for ln in lines if ln.startswith("Smith,Jon,")]
        if len(jon) != 1:
            problems.append("the Jon Smith row was not found in data/course_customers.csv")
        else:
            changed = jon[0].replace("New York", "Brooklyn")
            if changed == jon[0]:
                problems.append("the city of the Jon Smith row was not found")
            with open(csv_path, "a", encoding="utf-8", newline="") as f:
                if not lines[-1].endswith(("\n", "\r\n")):
                    f.write("\n")
                f.write(changed)
            con = fresh(copy)
            proof = last(con, SOLUTIONS["B15"])
            got = rows(con, proof)
            tuned = rows(con, last(con, SOLUTIONS["B15"], -2))
            if not got or len(tuned) <= 11:
                problems.append(f"B15: a customer that differs only in City gave {len(got)} proof rows "
                                f"and {len(tuned)} tuned rows")
            else:
                print("ok    the proof query of the scoring lab shows a difference when a left-out column differs")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)

    # 5e. The phone solution gives the answer for new input (a table in the course file, not a CSV).
    con = fresh()
    run_file(con, SOLUTIONS["B11"])
    con.execute("CREATE OR REPLACE TABLE course.Phone AS SELECT * FROM "
                "(VALUES ('(212) 555-0199 EXT 12'), ('212-555-0100 x7'), ('555-0100')) AS t(PhoneNumber)")
    got = rows(con, last(con, SOLUTIONS["B11"]))
    if got != [["212", "555", "0100", "7"], ["212", "555", "0199", "12"]]:
        problems.append(f"B11: new phone numbers gave {got}")
    else:
        print("ok    new phone numbers change the phone solution (upper and lower case extension marks)")

    # 5f. The collation solution gives the answer for new values.
    con = fresh()
    run_file(con, SOLUTIONS["B12"])
    con.execute("DELETE FROM course.Collations")
    con.execute("INSERT INTO course.Collations VALUES ('Lehmer', 'LEHMER', 'Lehman')")
    con.execute("DELETE FROM course.SingleCollation")
    con.execute("INSERT INTO course.SingleCollation SELECT * FROM course.Collations")
    found = bc.statements(con, SOLUTIONS["B12"])
    got = rows(con, found[6][0])
    if got != [["Equal!", "Not Equal!", "Not Equal!"]]:
        problems.append(f"B12: new values gave {got}")
    else:
        print("ok    new values change the collation solution")

    # 5g. The classification solution gives the answer for new values.
    con = fresh()
    run_file(con, SOLUTIONS["B14"])
    con.execute("CREATE OR REPLACE TABLE course.UDF AS SELECT * FROM "
                "(VALUES ('Maybe'), ('12/31/2022'), ('1E3'), ('1950'), ('Yes')) AS t(UserDefinedField)")
    found = bc.statements(con, SOLUTIONS["B14"])
    got = dict(tuple(x) for x in rows(con, found[2][0]))
    want = {"Maybe": "Unknown", "12/31/2022": "Datetime", "1E3": "Scientific Notation",
            "1950": "Year?", "Yes": "Boolean"}
    if got != want:
        problems.append(f"B14: new values gave {got}")
    else:
        print("ok    new values change the classification solution")

    if problems:
        print("FAIL")
        for p in problems:
            print("  - " + p)
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
