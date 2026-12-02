#!/usr/bin/env python3
"""Check the capstone data and lab files, and test the reference solution on new input.

Run me when: you change data/capstone/, a capstone lab file or a case in cases.json.

    python3 exercises/course/capstone/check_files.py

The checks:

1. The two CSV files agree with the generator (build_data.py), have the right shape (41 rows: 29 `match`,
   8 `none`, 4 `trap`), and have only invented values (example.com or .test email, 555 phone exchange).
2. Each lab file runs from empty state, statement by statement, with no error.
3. The SQL of every case that names a file is in that file word for word (white space does not count).
4. The student file has no solution in it, does not read the answer key, and each exercise has a CHECK line.
   The solution has a CHECK line.
5. The reference solution reads its input: a new incoming row changes the result.

The exit code is 0 for a pass and 1 for a failure.
"""
import csv
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build_cases as bc  # noqa: E402

REPO = bc.REPO
STUDENT = dict(bc.FILES)["A18"]
SOLUTION = dict(bc.FILES)["B18"]
SOLUTION_TEXT = [r"^-- SOLUTION", r"CREATE OR REPLACE MACRO", r"\bQUALIFY\b", r"name_points", r"CapstoneScore"]


def squash(text):
    return re.sub(r"\s+", " ", text).strip()


def main():
    problems = []
    os.chdir(REPO)

    # 1. The data.
    gen = subprocess.run([sys.executable, os.path.join(HERE, "build_data.py"), "--check"],
                         capture_output=True, text=True)
    if gen.returncode != 0:
        problems.append("data/capstone/ differs from build_data.py: " + gen.stdout.strip())
    else:
        print("ok    data/capstone/ agrees with the generator")
    with open(os.path.join(REPO, "data", "capstone", "incoming.csv"), encoding="utf-8", newline="") as f:
        inc_raw = f.read()
    with open(os.path.join(REPO, "data", "capstone", "truth.csv"), encoding="utf-8", newline="") as f:
        truth_raw = f.read()
    inc = list(csv.DictReader(inc_raw.splitlines()))
    truth = list(csv.DictReader(truth_raw.splitlines()))
    with open(os.path.join(REPO, "data", "customers.csv"), encoding="utf-8", newline="") as f:
        master_ids = {r["id"] for r in csv.DictReader(f)}
    if "\r" in inc_raw or "\r" in truth_raw or not inc_raw.endswith("\n") or not truth_raw.endswith("\n"):
        problems.append("capstone CSV files must use LF and end with a newline")
    kinds = {}
    for t in truth:
        kinds[t["kind"]] = kinds.get(t["kind"], 0) + 1
    if len(inc) != len(truth) or [r["incoming_id"] for r in inc] != [t["incoming_id"] for t in truth]:
        problems.append("incoming.csv and truth.csv do not have the same incoming_id values")
    if kinds != {"match": 29, "none": 8, "trap": 4}:
        problems.append(f"kinds of truth.csv are {kinds}")
    for t in truth:
        if t["kind"] == "match" and t["customer_id"] not in master_ids:
            problems.append(f"truth {t['incoming_id']}: customer {t['customer_id']} is not in the master")
        if t["kind"] != "match" and t["customer_id"] != "":
            problems.append(f"truth {t['incoming_id']}: a {t['kind']} row has a customer_id")
        if not t["why"].strip():
            problems.append(f"truth {t['incoming_id']}: no why")
    for r in inc:
        for col in ("email",):
            v = (r[col] or "").strip().lower()
            if v and not re.search(r"@(example\.com|[a-z]+\.test)$", v):
                problems.append(f"incoming {r['incoming_id']}: email {v!r} is not an invented address")
        for col in ("phone1", "phone2"):
            digits = re.sub(r"\D", "", r[col] or "")
            if digits and digits[-7:-4] != "555":
                problems.append(f"incoming {r['incoming_id']}: phone {r[col]!r} has no 555 exchange")
    dirt = {"zero-width space": "​", "no-break space": " ", "accent": "é"}
    for name, ch in dirt.items():
        if ch not in inc_raw:
            problems.append(f"incoming.csv has no {name}")
    print(f"ok    the data has {len(inc)} rows: {kinds}")

    # 2. Each file runs from empty state.
    texts = {}
    for path in (STUDENT, SOLUTION):
        con = bc.fresh()
        try:
            n = 0
            for sql in bc.statements(con, path):
                con.execute(sql)
                n += 1
            print(f"ok    runs: {path} ({n} statements)")
        except Exception as err:
            problems.append(f"{path}: {type(err).__name__}: {err}")
        texts[path] = squash(bc.read(path))

    # 3. Case SQL is in its file.
    with open(bc.CASES, encoding="utf-8") as f:
        data = json.load(f)
    for case in data["cases"]:
        if "file" not in case:
            continue
        sql = squash("\n".join(case["sql"]) if isinstance(case["sql"], list) else case["sql"])
        if sql not in texts[case["file"]]:
            problems.append(f"{case['id']}: its SQL is not in {case['file']}")
    print("ok    every file case is in its lab file")

    # 4. The student file has no solution; each exercise has a CHECK line.
    body = bc.read(STUDENT)
    for pattern in SOLUTION_TEXT:
        if re.search(pattern, body, re.M):
            problems.append(f"{STUDENT} seems to have a solution in it ({pattern})")
    if re.search(r"truth", body, re.I):
        problems.append(f"{STUDENT} mentions the answer key")
    exercises = len(re.findall(r"^-- EXERCISE \d+", body, re.M | re.I))
    checks = len(re.findall(r"^-- CHECK:", body, re.M))
    if exercises == 0 or checks < exercises:
        problems.append(f"{STUDENT}: {exercises} exercise(s) but {checks} CHECK line(s)")
    if not re.search(r"^-- CHECK:", bc.read(SOLUTION), re.M):
        problems.append(f"{SOLUTION} has no CHECK line")
    print("ok    the student file has no solution, no answer key, and a CHECK line for each exercise")

    # 5. The solution reads its input: a new incoming row changes the result.
    con = bc.fresh()
    stmts = bc.statements(con, SOLUTION)
    for sql in stmts[:-1]:
        con.execute(sql)
    con.execute("DELETE FROM course.CapstoneIncoming")
    # Customer 79 with dirt: capitals, a long street word, a ZIP+4, and a phone with brackets.
    con.execute("INSERT INTO course.CapstoneIncoming (incoming_id, first_name, last_name, address, city, "
                "state, zip, phone1, email) VALUES (900, 'DOROTHY', 'CHESTERFIELD', '469 Outwater Lane', "
                "'San Diego', 'CA', '92126-7834', '(858) 555-7834', ' Dorothy@Example.com ')")
    con.execute("INSERT INTO course.CapstoneIncoming (incoming_id, first_name, last_name, address, city, "
                "state, zip, phone1) VALUES (901, 'Nobody', 'Nowhere', '1 Test Way', 'Testville', 'TX', "
                "'75001', '972-555-0100')")
    con.execute(stmts[-2])  # the scoring table is the last-but-one statement
    got = [list(r) for r in con.execute(stmts[-1]).fetchall()]
    if got != [[900, 79, 100]]:
        problems.append(f"new input gave {got}")
    else:
        print("ok    a new incoming row changes the result of the solution")

    if problems:
        print("FAIL")
        for p in problems:
            print("  - " + p)
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
