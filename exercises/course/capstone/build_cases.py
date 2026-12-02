#!/usr/bin/env python3
"""Write cases.json of the capstone course section from the capstone lab files and the answer key.

Run me when: you change the capstone lab files or data/capstone/, and you have read the new results.

    python3 exercises/course/capstone/build_cases.py          # print every result, change nothing
    python3 exercises/course/capstone/build_cases.py --write  # write cases.json

The cases run in this order on one in-memory database:

1. The statements of the student file (A18-nn) and of the reference solution (B18-nn), each with the result it gives now.
2. Cases written here (CAP-nn) that compare the lists with the answer key `data/capstone/truth.csv`:
   the size and kinds of the list, the naive exact match (it must find fewer than half of the true matches),
   and the counts of the reference solution (found, missed, false). Read the printed counts before you use --write.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, REPO)

CASES = os.path.join(HERE, "cases.json")
FILES = [
    ("A18", "Course/Lab-Files-For-Students/18a-Lab-Capstone.sql"),
    ("B18", "Course/Lab-Solutions/18b-Lab-Capstone-Solutions.sql"),
]
MAKES_OBJECT = ("CREATE", "INSERT", "SET")

SETUP = [
    "CREATE SCHEMA IF NOT EXISTS course",
    "CREATE OR REPLACE TABLE course.CapstoneTruth AS SELECT * FROM read_csv('data/capstone/truth.csv', "
    "header = true, columns = {'incoming_id': 'INTEGER', 'customer_id': 'INTEGER', 'kind': 'VARCHAR', "
    "'why': 'VARCHAR'})",
]

# (id, SQL). The expected result is the result now. The SQL in these cases is not in a lab file.
EXTRA = [
    ("CAP-00", "SELECT kind, count(*) AS n FROM course.CapstoneTruth GROUP BY kind ORDER BY kind"),
    ("CAP-01",
     "SELECT count(*) AS n, count(DISTINCT incoming_id) AS ids, min(incoming_id) AS first_id, "
     "max(incoming_id) AS last_id FROM course.CapstoneIncoming"),
    # The naive match: exact first and last name. It must find fewer than half of the true matches.
    ("CAP-02",
     "SELECT count(DISTINCT T.incoming_id) AS found, "
     "(SELECT count(*) FROM course.CapstoneTruth WHERE kind = 'match') AS true_matches, "
     "count(DISTINCT T.incoming_id) * 2 < (SELECT count(*) FROM course.CapstoneTruth WHERE kind = 'match') "
     "AS fewer_than_half "
     "FROM course.CapstoneIncoming I "
     "INNER JOIN crm.Customer C ON I.first_name = C.first_name AND I.last_name = C.last_name "
     "INNER JOIN course.CapstoneTruth T ON T.incoming_id = I.incoming_id AND T.customer_id = C.id"),
    # The reference solution against the answer key. found: a true match with the right customer.
    # wrong_customer: a true match with another customer. none_reported, trap_reported: rows that must not match.
    ("CAP-03",
     "WITH Reported AS (SELECT incoming_id, customer_id FROM course.CapstoneScore WHERE score >= 85), "
     "Counts AS ("
     "SELECT "
     "count(*) FILTER (WHERE T.kind = 'match' AND T.customer_id = R.customer_id) AS found, "
     "count(*) FILTER (WHERE T.kind = 'match' AND T.customer_id <> R.customer_id) AS wrong_customer, "
     "count(*) FILTER (WHERE T.kind = 'none') AS none_reported, "
     "count(*) FILTER (WHERE T.kind = 'trap') AS trap_reported, "
     "(SELECT count(*) FROM course.CapstoneTruth WHERE kind = 'match') AS true_matches "
     "FROM Reported R INNER JOIN course.CapstoneTruth T ON T.incoming_id = R.incoming_id) "
     "SELECT found, true_matches - found AS missed, wrong_customer + none_reported + trap_reported AS false_reported, "
     "wrong_customer, none_reported, trap_reported, "
     "found >= 26 AND none_reported = 0 AND trap_reported <= 1 AS meets_target "
     "FROM Counts"),
]


def read(path):
    with open(os.path.join(REPO, path), encoding="utf-8") as f:
        return f.read()


def statements(con, path):
    """Return the SQL of each statement, without its leading comment lines."""
    result = []
    for s in con.extract_statements(read(path)):
        lines = s.query.strip().split("\n")
        while lines and (lines[0].lstrip().startswith("--") or not lines[0].strip()):
            lines.pop(0)
        result.append("\n".join(lines))
    return result


def fresh():
    from exercises.env.load import connect
    con = connect()
    for sql in SETUP:
        con.execute(sql)
    return con


def result_of(con, sql):
    from exercises.notebook import _norm
    cur = con.execute(sql)
    columns = [d[0] for d in cur.description] if cur.description else []
    rows = [_norm(list(r)) for r in cur.fetchall()]
    return columns, rows


def main():
    write = "--write" in sys.argv
    os.chdir(REPO)
    con = fresh()
    cases = []

    def add(cid, inventory, sql, extra=None):
        first = sql.lstrip().split(None, 1)[0].upper()
        columns, rows = result_of(con, sql)
        case = {"id": cid, "inventory": inventory, "sql": sql.split("\n")}
        if extra:
            case.update(extra)
        if first in MAKES_OBJECT:
            case["expect"] = {"row_count": len(rows)}
            print(f"{cid}: {first} ...")
        else:
            case["expect"] = {"columns": columns, "rows": rows}
            if "ORDER BY" not in sql.upper():
                case["expect"]["unordered"] = True
            print(f"{cid}: {columns}")
            for r in rows if len(rows) <= 12 else rows[:3] + [["... %d rows" % len(rows)]]:
                print("    ", r)
        cases.append(case)

    for tag, path in FILES:
        print(f"=== {tag} {path}")
        for n, sql in enumerate(statements(con, path)):
            add(f"{tag}-{n:02d}", f"FILE:{path}", sql, {"file": path})
        if tag == "B18":
            print("=== answer key")
            for cid, sql in EXTRA:
                add(cid, f"CAPSTONE:{cid}", sql)
    if write:
        data = {"section": "capstone", "inventoried": False, "setup": SETUP, "cases": cases}
        with open(CASES, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1, ensure_ascii=True)
            f.write("\n")
        print(f"wrote {len(cases)} cases to {CASES}")


if __name__ == "__main__":
    main()
