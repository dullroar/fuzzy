"""Lesson cases: one canonical SQL text for the notebook and the terminal runner.

Run me when: a notebook cell must show and run a lesson query, or a script must check one.

A chapter keeps its cases in `exercises/cases/NN/cases.json` (a course section in
`exercises/course/<section>/cases.json`). The file looks like this:

    {
      "chapter": "03",
      "notebook": "03-Names-Names-Names.ipynb",
      "setup": [],
      "cases": [
        {"id": "NB03-C012", "inventory": "NB03-C012",
         "sql": ["SELECT first_name", "FROM crm.Customer", "LIMIT 1"],
         "expect": {"columns": ["first_name"], "rows": [["Ann"]]}}
      ]
    }

`id` is unique in the file. `inventory` is the ID in `exercises/inventory.tsv`. `sql` is a
string or a list of lines. `setup` is a list of SQL strings to run once, after the teaching
tables load. `{case_dir}` in a setup string becomes the folder of the cases file.

The `expect` object can have these keys:

- `rows`: the exact rows. Numbers match within `tol` (default 1e-9). Use `null` for NULL.
- `unordered`: true to compare rows as a set of rows (use it when the SQL has ties).
- `columns`: the column names, in order.
- `row_count`: the number of rows.
- `error`: text that must be in the error message. The SQL must fail. Use it for a lesson
  that must fail on purpose.

A notebook cell shows and runs a case like this:

    from exercises.notebook import start, case
    start("03")
    case("NB03-C012")
"""
import datetime
import decimal
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
if REPO not in sys.path:
    sys.path.insert(0, REPO)

CASES_ENV = "FUZZY_CASES_FILE"   # the runner sets this to choose the cases file
LOG_ENV = "FUZZY_CASE_LOG"       # the runner sets this; each case that ran adds its ID
DATA_ENV = "FUZZY_DATA_DIR"      # the folder of CSV files to load, if not data/
EXPECT_KEYS = {"rows", "unordered", "columns", "row_count", "error", "tol"}


class CaseError(Exception):
    """A cases file is wrong, or a case did not give the expected result."""


def chapter_file(chapter, root=None):
    return os.path.join(root or os.path.join(HERE, "cases"), str(chapter), "cases.json")


def course_file(section, root=None):
    return os.path.join(root or os.path.join(HERE, "course"), str(section), "cases.json")


def load_cases(path):
    """Read and check a cases file. Return the data with `sql` as one string for each case."""
    if not os.path.isfile(path):
        raise CaseError(f"no cases file at {path}. Add one (see exercises/README.md, "
                        f"'Add cases for a chapter') before the runner can check it")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except ValueError as err:
        raise CaseError(f"{path} is not valid JSON: {err}")
    if not isinstance(data, dict) or not isinstance(data.get("cases"), list):
        raise CaseError(f"{path} must be an object with a list named 'cases'")
    if not data["cases"]:
        raise CaseError(f"{path} has an empty 'cases' list")
    seen = set()
    for i, case in enumerate(data["cases"]):
        where = f"{path}: case {i + 1}"
        if not isinstance(case, dict):
            raise CaseError(f"{where} must be an object")
        cid = case.get("id")
        if not cid or not isinstance(cid, str):
            raise CaseError(f"{where} has no 'id'")
        where = f"{path}: case {cid}"
        if cid in seen:
            raise CaseError(f"{where} appears twice")
        seen.add(cid)
        sql = case.get("sql")
        if isinstance(sql, list):
            sql = "\n".join(sql)
        if not isinstance(sql, str) or not sql.strip():
            raise CaseError(f"{where} has no 'sql'")
        case["sql"] = sql
        if not case.get("inventory"):
            raise CaseError(f"{where} has no 'inventory' ID")
        expect = case.get("expect")
        if not isinstance(expect, dict) or not (expect.keys() & {"rows", "columns", "row_count", "error"}):
            raise CaseError(f"{where} needs an 'expect' with rows, columns, row_count or error")
        unknown = set(expect) - EXPECT_KEYS
        if unknown:
            raise CaseError(f"{where} has unknown expect keys: {', '.join(sorted(unknown))}")
    data["path"] = path
    return data


def _norm(value):
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, decimal.Decimal):
        return float(value)
    if isinstance(value, (datetime.date, datetime.datetime, datetime.time)):
        return value.isoformat()
    if isinstance(value, (list, tuple)):
        return [_norm(v) for v in value]
    return value


def _same(a, b, tol):
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_same(x, y, tol) for x, y in zip(a, b))
    if (isinstance(a, (int, float)) and isinstance(b, (int, float))
            and not isinstance(a, bool) and not isinstance(b, bool)):
        if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b):
            return True
        return abs(a - b) <= tol
    return a == b


def _sort_key(row):
    return json.dumps(row, sort_keys=True, default=str)


def execute(con, sql):
    """Run sql. Return (columns, rows). A statement with no result gives ([], [])."""
    cur = con.execute(sql)
    if cur.description is None:
        return [], []
    columns = [d[0] for d in cur.description]
    rows = [_norm(list(r)) for r in cur.fetchall()]
    return columns, rows


def run_case(con, case):
    """Run one case. Return (problems, columns, rows, error). `problems` is empty when it passes."""
    expect = case["expect"]
    cid = case["id"]
    columns, rows, error = [], [], None
    try:
        columns, rows = execute(con, case["sql"])
    except Exception as err:  # the SQL can fail on purpose
        error = f"{type(err).__name__}: {err}"
    problems = []
    if "error" in expect:
        want = str(expect["error"]).lower()
        if error is None:
            problems.append(f"{cid}: the SQL should fail with '{expect['error']}' but it ran "
                            f"and gave {len(rows)} row(s)")
        elif want not in error.lower():
            problems.append(f"{cid}: the SQL failed with a different error.\n"
                            f"  expected text: {expect['error']}\n  actual error: {error}")
        return problems, columns, rows, error
    if error is not None:
        problems.append(f"{cid}: SQL error.\n  {error}\n  SQL:\n    "
                        + case["sql"].replace("\n", "\n    "))
        return problems, columns, rows, error
    if "columns" in expect and [c.lower() for c in columns] != [str(c).lower() for c in expect["columns"]]:
        problems.append(f"{cid}: wrong columns.\n  expected: {expect['columns']}\n  actual:   {columns}")
    if "row_count" in expect and len(rows) != expect["row_count"]:
        problems.append(f"{cid}: wrong row count. expected {expect['row_count']}, actual {len(rows)}")
    if "rows" in expect:
        want = [_norm(r) for r in expect["rows"]]
        tol = expect.get("tol", 1e-9)
        got = rows
        if expect.get("unordered"):
            want = sorted(want, key=_sort_key)
            got = sorted(got, key=_sort_key)
        if not _same(got, want, tol):
            problems.append(f"{cid}: wrong rows.\n  expected: {want}\n  actual:   {got}")
    return problems, columns, rows, error


def prepare(con, data, case_dir=None):
    """Run the setup statements of a cases file on con."""
    case_dir = case_dir or os.path.dirname(os.path.abspath(data["path"]))
    for statement in data.get("setup") or []:
        con.execute(statement.replace("{case_dir}", case_dir.replace("\\", "/")))


# ---------------------------------------------------------------- notebook side

_state = {"data": None, "con": None, "chapter": None}


def start(chapter=None, cases_file=None):
    """Choose the cases for this notebook and load the data. Call it once, in the setup cell."""
    from exercises.env.load import connect
    path = os.environ.get(CASES_ENV) or cases_file or chapter_file(chapter)
    data = load_cases(path)
    con = connect(data_dir=os.environ.get(DATA_ENV) or None)
    prepare(con, data)
    _state.update(data=data, con=con, chapter=chapter)
    return con


def case(case_id, caption=None, show_sql=True):
    """Show the SQL of a case and its result. Raise CaseError if the result is not the expected one.

    With a caption, the result table shows it as a table caption."""
    if _state["data"] is None:
        raise CaseError("call start('NN') in an earlier cell before case()")
    found = [c for c in _state["data"]["cases"] if c["id"] == case_id]
    if not found:
        raise CaseError(f"no case {case_id} in {_state['data']['path']}")
    c = found[0]
    from IPython.display import Markdown, display
    if show_sql:
        display(Markdown("```sql\n" + c["sql"].rstrip() + "\n```"))
    problems, columns, rows, error = run_case(_state["con"], c)
    if problems:
        raise CaseError("\n".join(problems))
    log = os.environ.get(LOG_ENV)
    if log:
        with open(log, "a", encoding="utf-8") as f:
            f.write(case_id + "\n")
    if "error" in c["expect"]:
        print("This query fails on purpose. The error is:")
        print(error)
        return None
    try:
        import pandas
        frame = pandas.DataFrame(rows, columns=columns)
        if caption:
            display(frame.style.set_caption(caption))
        else:
            display(frame)
    except ImportError:
        if caption:
            print(caption)
        print(columns)
        for r in rows:
            print(r)
    return None
