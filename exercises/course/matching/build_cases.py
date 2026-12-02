#!/usr/bin/env python3
"""Write cases.json of the matching course section from the statements of the course files.

Run me when: you add or change a statement in a Course file named below, and you have read the new result.

    python3 exercises/course/matching/build_cases.py          # print every result, change nothing
    python3 exercises/course/matching/build_cases.py --write  # write cases.json

For each file, in the order of FILES, the script runs the statements on a new in-memory database that has
the teaching tables and the setup script of the course. The expected result of a statement is the result
it gives now. Read the printed results before you use --write: they are the answers the cases protect.
A statement that makes an object expects its row count. A statement with no ORDER BY expects its rows as
a set. A statement that follows a comment with "causes an error" must fail with a collation error.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, REPO)

import duckdb  # noqa: E402

CASES = os.path.join(HERE, "cases.json")
SETUP_FILE = "Course/00-Setup-Scripts.sql"
REVIEW_CASES = os.path.join(HERE, "..", "review", "cases.json")

# (tag, file). The order is the order the cases run in.
FILES = [
    ("D09", "Course/09-Data-Names.sql"),
    ("D10", "Course/10-Data-Addresses.sql"),
    ("D11", "Course/11-Data-Phone-Numbers.sql"),
    ("D12", "Course/12-Data-Bad-Characters.sql"),
    ("D13", "Course/13-Fuzzy-Data-Quality.sql"),
    ("D14", "Course/14-Fuzzy-Orthogonal-Data.sql"),
    ("D15", "Course/15-Fuzzy-Scoring.sql"),
    ("A09", "Course/Lab-Files-For-Students/09a-Lab-Parsing-Names.sql"),
    ("A10", "Course/Lab-Files-For-Students/10a-Lab-Parsing-Addresses.sql"),
    ("A11", "Course/Lab-Files-For-Students/11a-Lab-Parsing-Phone-Numbers.sql"),
    ("A12", "Course/Lab-Files-For-Students/12a-Lab-COLLATE.sql"),
    ("A14", "Course/Lab-Files-For-Students/14a-Lab-Orthogonal-Data.sql"),
    ("A15", "Course/Lab-Files-For-Students/15a-Lab-Scoring.sql"),
    ("B09", "Course/Lab-Solutions/09b-Lab-Parsing-Names-Solutions.sql"),
    ("B10", "Course/Lab-Solutions/10b-Lab-Parsing-Addresses-Solutions.sql"),
    ("B11", "Course/Lab-Solutions/11b-Lab-Parsing-Phone-Numbers-Solutions.sql"),
    ("B12", "Course/Lab-Solutions/12b-Lab-COLLATE-Solutions.sql"),
    ("B13", "Course/Lab-Solutions/13a-Lab-Data-Quality.sql"),
    ("B14", "Course/Lab-Solutions/14b-Lab-Orthogonal-Data-Solutions.sql"),
    ("B15", "Course/Lab-Solutions/15b-Lab-Scoring-Solutions.sql"),
]
MAKES_OBJECT = ("CREATE", "INSERT", "SET")


def read(path):
    with open(os.path.join(REPO, path), encoding="utf-8") as f:
        return f.read()


def statements(con, path):
    """Return (sql, comment) for each statement: the text without its leading comment lines, and those lines."""
    result = []
    for s in con.extract_statements(read(path)):
        lines = s.query.strip().split("\n")
        comment = []
        while lines and (lines[0].lstrip().startswith(("--", "/*")) or not lines[0].strip()):
            if lines[0].lstrip().startswith("/*"):  # a block comment: remove it up to its last line
                while lines and "*/" not in lines[0]:
                    comment.append(lines.pop(0))
            comment.append(lines.pop(0))
        result.append(("\n".join(lines), "\n".join(comment)))
    return result


def fresh(data_dir=None):
    """A new database with the teaching tables, as the runner makes it."""
    from exercises.env.load import connect
    return connect(data_dir=data_dir)


def normalize(value):
    from exercises.notebook import _norm
    return _norm(value)


def main():
    write = "--write" in sys.argv
    with open(REVIEW_CASES, encoding="utf-8") as f:
        setup = json.load(f)["setup"]
    con = fresh()
    for sql in setup:
        con.execute(sql)
    cases = []
    for tag, path in FILES:
        print(f"=== {tag} {path}")
        for n, (sql, comment) in enumerate(statements(con, path)):
            cid = f"{tag}-{n:02d}"
            case = {"id": cid, "inventory": f"FILE:{path}", "file": path, "sql": sql.split("\n")}
            first = sql.lstrip().split(None, 1)[0].upper()
            try:
                cur = con.execute(sql)
                columns = [d[0] for d in cur.description] if cur.description else []
                rows = [normalize(list(r)) for r in cur.fetchall()]
            except Exception as err:
                if "causes an error" not in comment:
                    raise SystemExit(f"{cid}: unexpected error: {err}")
                case["expect"] = {"error": "different collation"}
                print(f"{cid}: error (on purpose): {str(err)[:70]}")
                cases.append(case)
                continue
            if first in MAKES_OBJECT:
                case["expect"] = {"row_count": len(rows)}
                print(f"{cid}: {first} ...")
            else:
                case["expect"] = {"columns": columns, "rows": rows}
                if "ORDER BY" not in sql.upper():
                    case["expect"]["unordered"] = True
                print(f"{cid}: {columns}")
                for r in rows:
                    print("    ", r)
            cases.append(case)
    if write:
        with open(CASES, "w", encoding="utf-8") as f:
            json.dump({"section": "matching", "setup": setup, "cases": cases}, f, indent=1, ensure_ascii=False)
            f.write("\n")
        print(f"wrote {len(cases)} cases to {CASES}")


if __name__ == "__main__":
    main()
