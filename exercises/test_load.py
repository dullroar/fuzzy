#!/usr/bin/env python3
"""Check that the CSVs in data/ load in DuckDB from a fresh start (the gate for step 03-duckdb).

Run me when: a file in data/, sql/setup/ or exercises/env/ changes.

    python3 exercises/test_load.py

The check needs only the duckdb Python package. It needs no server, DSN, container or network.
If the duckdb command line program is on PATH, the check also compares its result with the
Python result for the same SQL. Without it, the check says so and skips only that comparison.
"""
import csv
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

from exercises.env.load import connect, load, setup_files  # noqa: E402

import duckdb  # noqa: E402

FAILURES = []


def check(name, actual, expected):
    if actual == expected:
        print(f"ok    {name}")
    else:
        print(f"FAIL  {name}: expected {expected!r}, got {actual!r}")
        FAILURES.append(name)


def one(con, sql):
    return con.sql(sql).fetchall()[0][0]


# One query for the Python and the CLI comparison. It returns one text value per row.
COMPARE_SQL = (
    "SELECT coalesce(State, '(none)') || ':' || Total "
    "FROM crm.CustomerCountByState WHERE Total > 0 ORDER BY Total DESC, State"
)

# Incoming records with no master record of the same first and last name.
UNMATCHED_SQL = """
SELECT incoming_id FROM dbo.PotentialMatches AS P
WHERE P.last_name IS NOT NULL
  AND NOT EXISTS (SELECT 1 FROM crm.Customer AS C
                  WHERE C.last_name = P.last_name AND C.first_name = P.first_name)
ORDER BY incoming_id
"""


def test_fresh_load():
    con = connect()
    check("customers count", one(con, "SELECT count(*) FROM crm.Customer"), 508)
    check("incoming count", one(con, "SELECT count(*) FROM dbo.PotentialMatches"), 34)
    check("postal count", one(con, "SELECT count(*) FROM ref.PostalAbbreviations"), 51)
    check("import count", one(con, "SELECT count(*) FROM staging.ImportCustomer"), 34)
    check("course customer count", one(con, "SELECT count(*) FROM course.Customer"), 10)
    check("course marketing count", one(con, "SELECT count(*) FROM course.MarketingList"), 9)
    check("customer id unique", one(con, "SELECT count(DISTINCT id) FROM crm.Customer"), 508)
    # Identifiers and dates stay text: leading zeros survive.
    check("zip is text",
          one(con, "SELECT typeof(zip) FROM crm.Customer LIMIT 1"), "VARCHAR")
    check("zip keeps leading zero",
          one(con, "SELECT count(*) FROM crm.Customer WHERE zip LIKE '0%'") > 0, True)
    check("incoming zip keeps leading zero",
          one(con, "SELECT zip FROM dbo.PotentialMatches WHERE incoming_id = 12"), "07009-3423")
    # Blanks are NULL, not empty strings.
    check("blank is NULL",
          one(con, "SELECT count(*) FROM crm.Customer WHERE first_name = ''"), 0)
    check("company-only records",
          one(con, "SELECT count(*) FROM crm.Customer WHERE first_name IS NULL"), 3)
    check("import NULL text is NULL",
          one(con, "SELECT count(*) FROM staging.ImportCustomer WHERE LastName IS NULL"), 3)
    check("course NULL spend",
          one(con, "SELECT count(*) FROM course.Customer WHERE TotalSpent IS NULL"), 1)
    # Views.
    check("state view rows", one(con, "SELECT count(*) FROM crm.CustomerCountByState"), 51)
    check("state view total", one(con, "SELECT sum(Total) FROM crm.CustomerCountByState"), 508)
    check("state view CA",
          one(con, "SELECT Total FROM crm.CustomerCountByState WHERE State = 'CA'"), 72)
    check("normalized phone has digits only",
          one(con, "SELECT count(*) FROM crm.NormalizedCustomer "
                   "WHERE regexp_matches(MobilePhone, '[^0-9]')"), 0)
    check("normalized view rows", one(con, "SELECT count(*) FROM crm.NormalizedCustomer"), 508)
    # A join and an unmatched ID.
    check("join on full name",
          one(con, "SELECT count(*) FROM dbo.PotentialMatches AS P JOIN crm.Customer AS C "
                   "ON C.last_name = P.last_name AND C.first_name = P.first_name"), 32)
    unmatched = [r[0] for r in con.sql(UNMATCHED_SQL).fetchall()]
    check("unmatched incoming ID 34 (Clive Snedley)", 34 in unmatched, True)
    check("no master record for Clive Snedley",
          one(con, "SELECT count(*) FROM crm.Customer "
                   "WHERE first_name = 'Clive' AND last_name = 'Snedley'"), 0)
    # Reload and reconnect give the same result.
    load(con)
    check("repeat load keeps the count", one(con, "SELECT count(*) FROM crm.Customer"), 508)
    check("repeat load keeps the view",
          one(con, "SELECT sum(Total) FROM crm.CustomerCountByState"), 508)
    check("reconnect gives the same rows",
          connect().sql(COMPARE_SQL).fetchall(), con.sql(COMPARE_SQL).fetchall())
    return [r[0] for r in con.sql(COMPARE_SQL).fetchall()]


def edit_customer_state(path, new_state):
    """Change the state of the first CA customer. Return the id that changed."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    header = rows[0]
    s = header.index("state")
    for row in rows[1:]:
        if row[s] == "CA":
            row[s] = new_state
            changed = row[header.index("id")]
            break
    with open(path, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    return changed


def test_edited_copy():
    """Copy the CSVs to a path with spaces, edit one value, reload, and see the difference."""
    with tempfile.TemporaryDirectory(prefix="fuzzy csv copy ") as tmp:
        folder = os.path.join(tmp, "my data")
        shutil.copytree(os.path.join(REPO, "data"), folder)
        edit_customer_state(os.path.join(folder, "customers.csv"), "NJ")
        con = connect(data_dir=folder)
        sql = "SELECT Total FROM crm.CustomerCountByState WHERE State = '%s'"
        check("edited copy: CA drops by one", one(con, sql % "CA"), 71)
        check("edited copy: NJ rises by one", one(con, sql % "NJ"), 53)
        check("edited copy: same row count", one(con, "SELECT count(*) FROM crm.Customer"), 508)
        # The original files did not change.
        check("original unchanged",
              one(connect(), sql % "CA"), 72)
        cli_compare(folder, edited=True, python_rows=[r[0] for r in con.sql(COMPARE_SQL).fetchall()])


def cli_rows(args_before, sql):
    cmd = ["duckdb", "-csv", "-noheader"]
    for statement in args_before:
        cmd += ["-c", statement]
    cmd += ["-c", sql]
    out = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, check=True).stdout
    return [line.strip('"') for line in out.splitlines() if line]


def cli_compare(data_dir=None, edited=False, python_rows=None):
    label = "edited copy" if edited else "repo data"
    if shutil.which("duckdb") is None:
        print(f"skip  CLI comparison ({label}): duckdb command not on PATH")
        return
    statements = []
    if data_dir is not None:
        statements.append("SET VARIABLE data_dir = '%s'" % data_dir.replace("'", "''"))
    statements += [".read sql/setup/01-tables.sql", ".read sql/setup/02-views.sql"]
    rows = cli_rows(statements, COMPARE_SQL)
    check(f"CLI result equals Python result ({label})", rows, python_rows)


def test_no_server_needed():
    for path in setup_files():
        with open(path, encoding="utf-8") as f:
            text = f.read().lower()
        for word in ("attach", "install ", "http://", "https://", "odbc"):
            check(f"{os.path.basename(path)} has no '{word.strip()}'", word in text, False)


def main():
    print("duckdb", duckdb.__version__)
    python_rows = test_fresh_load()
    cli_compare(python_rows=python_rows)
    test_edited_copy()
    test_no_server_needed()
    if FAILURES:
        print(f"\n{len(FAILURES)} check(s) failed")
        return 1
    print("\nall checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
