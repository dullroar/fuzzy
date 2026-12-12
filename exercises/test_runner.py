#!/usr/bin/env python3
"""Check the case runner with a small fixture (the gate for step 04-runner).

Run me when: exercises/run.py or exercises/notebook.py changes.

    python3 exercises/test_runner.py

The fixture is a CSV with a known match and a near miss. The check covers ties, NULL values,
expected errors and a wrong score. It also checks that a missing case, a stale output with
broken SQL and an unexpected cell error each fail. It needs only duckdb, nbformat and nbclient.
"""
import copy
import json
import os
import shutil
import sys
import tempfile
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

import nbformat  # noqa: E402

from exercises import run as runner  # noqa: E402
from exercises.test_load import edit_customer_state  # noqa: E402

FAILURES = []

PEOPLE = """id,name,city
1,Ann Smith,Boston
2,Ann Smyth,Boston
3,Bob Lee,
4,Cy Poe,Austin
5,Ann Smith,Boston
"""

SETUP = ["CREATE OR REPLACE TABLE people AS "
         "SELECT * FROM read_csv('{case_dir}/people.csv', header=true)"]

PAIRS = ("SELECT a.id, b.id FROM people a JOIN people b ON a.id < b.id "
         "AND levenshtein(a.name, b.name) = 1")


def case(cid, sql, **expect):
    return {"id": cid, "inventory": cid, "sql": sql, "expect": expect}


def good_cases():
    return [
        case("FX-MATCH", "SELECT a.id, b.id FROM people a JOIN people b ON a.id < b.id "
             "AND a.name = b.name", rows=[[1, 5]], columns=["id", "id"]),
        case("FX-NEAR", PAIRS, rows=[[2, 5], [1, 2]], unordered=True),           # a tie: any order
        case("FX-ORDERED", "SELECT id FROM people WHERE name = 'Ann Smith' ORDER BY id",
             rows=[[1], [5]], row_count=2),
        case("FX-NULL", "SELECT city FROM people WHERE id = 3", rows=[[None]]),
        case("FX-SCORE", "SELECT 1 - levenshtein('Ann Smith', 'Ann Smyth') / 9.0 AS score",
             rows=[[8 / 9]], columns=["score"]),
        case("FX-ERROR", "SELECT CAST('abc' AS INTEGER)", error="Conversion"),
    ]


def write_nb(path, sources, stale_output=False):
    nb = nbformat.v4.new_notebook()
    cells = []
    for src in sources:
        cell = nbformat.v4.new_code_cell(src)
        if stale_output:
            cell.outputs = [nbformat.v4.new_output("stream", name="stdout", text="stale result\n")]
        cells.append(cell)
    nb.cells = cells
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    nbformat.write(nb, path)


def make_fixture(folder, cases=None, notebook_cases=None, extra_cells=(), stale=False):
    """Write people.csv, cases.json, an inventory and a notebook. Return the cases file path."""
    os.makedirs(folder, exist_ok=True)
    cases = cases if cases is not None else good_cases()
    with open(os.path.join(folder, "people.csv"), "w", encoding="utf-8", newline="") as f:
        f.write(PEOPLE)
    data = {"chapter": "fx", "notebook": os.path.join(folder, "fx.ipynb"), "setup": SETUP, "cases": cases}
    path = os.path.join(folder, "cases.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    ids = notebook_cases if notebook_cases is not None else [c["id"] for c in cases]
    sources = ["from exercises.notebook import start, case\nstart('fx')"]
    sources += [f"case('{i}')" for i in ids] + list(extra_cells)
    write_nb(data["notebook"], sources, stale_output=stale)
    inv = os.path.join(folder, "inventory.tsv")
    with open(inv, "w", encoding="utf-8") as f:
        f.write("id\tsource\n")
        for c in cases:
            f.write(f"{c['id']}\tfx.ipynb\n")
        f.write("OTHER\tother.ipynb\n")
    return path, inv


def expect_fail(name, problems, *needles):
    """The run must report a problem that has every needle."""
    text = "\n".join(problems)
    if not problems:
        print(f"FAIL  {name}: the runner found no problem")
        FAILURES.append(name)
    elif not all(n.lower() in text.lower() for n in needles):
        print(f"FAIL  {name}: message lacks {needles}:\n{text}")
        FAILURES.append(name)
    else:
        print(f"ok    {name}")


def expect_pass(name, problems):
    if problems:
        print(f"FAIL  {name}: unexpected problems:\n" + "\n".join(problems))
        FAILURES.append(name)
    else:
        print(f"ok    {name}")


def run_sql_only(tmp, mutate):
    """Write the good cases, apply mutate(list of cases), and run the SQL only."""
    cases = copy.deepcopy(good_cases())
    mutate(cases)
    path, inv = make_fixture(os.path.join(tmp, f"sql{len(os.listdir(tmp))}"), cases)
    return runner.run_cases_file(path, sql_only=True, inventory=inv)


def by_id(cases, cid):
    return next(c for c in cases if c["id"] == cid)


def test_fixture(tmp):
    path, inv = make_fixture(os.path.join(tmp, "good"))
    expect_pass("good fixture: SQL and notebook pass", runner.run_cases_file(path, inventory=inv))

    expect_pass("one case by hand", runner.run_cases_file(path, only="FX-NEAR", inventory=inv))
    expect_fail("unknown case ID", runner.run_cases_file(path, only="FX-NOPE", inventory=inv),
                "no case FX-NOPE", "FX-NEAR")


def test_expectations(tmp):
    def wrong_score(cases):
        by_id(cases, "FX-SCORE")["expect"]["rows"] = [[0.5]]
    expect_fail("wrong score fails", run_sql_only(tmp, wrong_score), "FX-SCORE", "wrong rows", "0.5")

    def tie_ordered(cases):  # the rows exist, but not in this order
        by_id(cases, "FX-NEAR")["expect"] = {"rows": [[2, 5], [1, 2]]}
    expect_fail("order matters unless unordered", run_sql_only(tmp, tie_ordered), "FX-NEAR", "wrong rows")

    def null_as_text(cases):  # NULL is not an empty string
        by_id(cases, "FX-NULL")["expect"]["rows"] = [[""]]
    expect_fail("NULL is not an empty string", run_sql_only(tmp, null_as_text), "FX-NULL")

    def near_miss_equal(cases):  # a near miss must not count as an exact match
        by_id(cases, "FX-MATCH")["expect"]["rows"] = [[1, 2]]
    expect_fail("near miss is not a match", run_sql_only(tmp, near_miss_equal), "FX-MATCH")

    def should_fail_but_runs(cases):
        by_id(cases, "FX-ERROR")["sql"] = "SELECT CAST('12' AS INTEGER)"
    expect_fail("expected error that does not happen", run_sql_only(tmp, should_fail_but_runs),
                "FX-ERROR", "should fail")

    def other_error(cases):
        by_id(cases, "FX-ERROR")["expect"]["error"] = "Catalog"
    expect_fail("different error", run_sql_only(tmp, other_error), "FX-ERROR", "different error")

    def broken_sql(cases):
        by_id(cases, "FX-MATCH")["sql"] = "SELEC id FROM people"
    expect_fail("SQL error shows the SQL", run_sql_only(tmp, broken_sql), "FX-MATCH", "SQL error", "SELEC")

    def wrong_columns(cases):
        by_id(cases, "FX-SCORE")["expect"]["columns"] = ["points"]
    expect_fail("wrong columns", run_sql_only(tmp, wrong_columns), "FX-SCORE", "wrong columns")

    def wrong_count(cases):
        by_id(cases, "FX-ORDERED")["expect"]["row_count"] = 3
    expect_fail("wrong row count", run_sql_only(tmp, wrong_count), "FX-ORDERED", "row count")

    def unknown_inventory(cases):
        by_id(cases, "FX-NULL")["inventory"] = "NOT-IN-INVENTORY"
    expect_fail("unknown inventory ID", run_sql_only(tmp, unknown_inventory), "NOT-IN-INVENTORY")

    def other_notebook(cases):
        by_id(cases, "FX-NULL")["inventory"] = "OTHER"
    expect_fail("inventory ID of another notebook", run_sql_only(tmp, other_notebook), "OTHER", "other.ipynb")

    def duplicate(cases):
        cases.append(copy.deepcopy(cases[0]))
    expect_fail("duplicate case ID", run_sql_only(tmp, duplicate), "appears twice")

    def no_expect(cases):
        by_id(cases, "FX-NULL")["expect"] = {}
    expect_fail("case without expectation", run_sql_only(tmp, no_expect), "FX-NULL", "expect")


def test_notebook_failures(tmp):
    cases = good_cases()
    ids = [c["id"] for c in cases]

    path, inv = make_fixture(os.path.join(tmp, "missing"), cases, notebook_cases=ids[:-1])
    expect_fail("case missing from the notebook", runner.run_cases_file(path, inventory=inv),
                "FX-ERROR", "did not run")

    path, inv = make_fixture(os.path.join(tmp, "oops"), cases, extra_cells=["raise ValueError('oops')"])
    expect_fail("unexpected cell error", runner.run_cases_file(path, inventory=inv), "cell failed", "oops")

    # Stale output on every cell, and one cell has broken SQL. The saved output cannot hide it.
    path, inv = make_fixture(os.path.join(tmp, "stale"), cases, stale=True,
                             extra_cells=["from exercises.notebook import _state\n"
                                          "_state['con'].sql('SELEC 1')"])
    expect_fail("stale output with broken SQL", runner.run_cases_file(path, inventory=inv),
                "cell failed", "SELEC")

    # Stale output only, with no cell that runs the case: nothing ran, so nothing passes.
    path, inv = make_fixture(os.path.join(tmp, "stale2"), cases, notebook_cases=[], stale=True)
    expect_fail("stale output does not count as a run", runner.run_cases_file(path, inventory=inv),
                "did not run")

    # The notebook case function fails on a wrong result, not only the SQL step.
    bad = copy.deepcopy(cases)
    by_id(bad, "FX-SCORE")["expect"]["rows"] = [[0.5]]
    path, inv = make_fixture(os.path.join(tmp, "badnb"), bad)
    data = runner.load_cases(path)
    expect_fail("wrong result in a notebook cell", runner.run_notebook(data), "cell failed", "FX-SCORE")


def test_missing_cases():
    out = runner.run_cases_file(os.path.join(tempfile.gettempdir(), "no-such-folder", "cases.json"))
    expect_fail("missing cases file", out, "no cases file", "README")
    with tempfile.TemporaryDirectory() as root:
        code = runner.main(["07", "--cases-root", root])
        expect_pass("missing chapter exits with 1",
                    [] if code == 1 else [f"missing chapter gave exit code {code}, expected 1"])
        code = runner.main(["--all", "--cases-root", root])
        expect_pass("--all fails when chapters are missing",
                    [] if code == 1 else [f"--all gave exit code {code}, expected 1"])


def test_edited_csv_changes_result(tmp):
    """The same case, on a copy of data/ with one edited row, gives the other documented answer."""
    cases = [case("FX-CA", "SELECT Total FROM crm.CustomerCountByState WHERE State = 'CA'", rows=[[72]])]
    path, inv = make_fixture(os.path.join(tmp, "edit"), cases)
    data = runner.load_cases(path)
    expect_pass("original data gives 72", runner.run_sql(data))
    copy_dir = os.path.join(tmp, "my data")
    shutil.copytree(os.path.join(REPO, "data"), copy_dir)
    edit_customer_state(os.path.join(copy_dir, "customers.csv"), "NJ")
    expect_fail("edited CSV changes the answer", runner.run_sql(data, data_dir=copy_dir), "FX-CA", "71")
    data["cases"][0]["expect"]["rows"] = [[71]]
    expect_pass("edited CSV gives 71", runner.run_sql(data, data_dir=copy_dir))


def write_cases(folder, cases, setup=None):
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "cases.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"chapter": "fx", "inventoried": False, "setup": setup or [], "cases": cases}, f)
    return path


def shown_text(path, case_id, caption):
    """Run case() in this process. Return everything that it displays, as one text."""
    import IPython.display
    from exercises import notebook as nbmod
    old = os.environ.get(nbmod.CASES_ENV)
    os.environ[nbmod.CASES_ENV] = path
    shown = []
    real_display = IPython.display.display
    IPython.display.display = lambda *objs, **kw: shown.extend(objs)  # no kernel here: collect the objects
    try:
        nbmod.start("fx")
        if caption is None:
            nbmod.case(case_id)
        else:
            nbmod.case(case_id, caption)
        return "\n".join((o._repr_html_() if hasattr(o, "_repr_html_") else "") or "" for o in shown)
    finally:
        IPython.display.display = real_display
        if old is None:
            os.environ.pop(nbmod.CASES_ENV, None)
        else:
            os.environ[nbmod.CASES_ENV] = old


def test_caption(tmp):
    path = write_cases(os.path.join(tmp, "caption"), [case("FX-ONE", "SELECT 1 AS one", rows=[[1]])])
    def caption_problems(text, expected):
        if f"<caption>{expected}</caption>" in text:
            return []
        return [f"the table caption is not '{expected}': {text[:200]}"]

    shown = shown_text(path, "FX-ONE", "Ann and Ann are close")
    expect_pass("a caption shows as a table caption", caption_problems(shown, "Ann and Ann are close"))
    expect_fail("a wrong caption fails", caption_problems(shown, "Ann and Bob are close"), "table caption")
    plain = shown_text(path, "FX-ONE", None)
    expect_fail("no caption, no caption element", caption_problems(plain, "Ann and Ann are close"),
                "table caption")


def test_error_text(tmp):
    cases = [case("FX-E1", "SELECT CAST('abc' AS INTEGER)", error="cOnVeRsIoN")]
    path = write_cases(os.path.join(tmp, "err"), cases)
    expect_pass("error text matches as a substring, ignoring case",
                runner.run_cases_file(path, sql_only=True, inventory=None))
    cases[0]["expect"]["error"] = "no such words in the message"
    path = write_cases(os.path.join(tmp, "err2"), cases)
    expect_fail("wrong error text fails", runner.run_cases_file(path, sql_only=True, inventory=None),
                "FX-E1", "different error", "no such words")


def test_sample_file(tmp):
    """A path in SQL is relative to the repository root, whatever the working folder is."""
    cases = [case("FX-S1", "SELECT count(*) FROM read_csv('data/postal_abbreviations.csv')", rows=[[51]])]
    path = write_cases(os.path.join(tmp, "sample"), cases)
    old = os.getcwd()
    os.chdir(tmp)
    try:
        problems = runner.run_cases_file(path, sql_only=True, inventory=None)
    finally:
        os.chdir(old)
    expect_pass("a sample file path is relative to the repository root", problems)
    cases[0]["sql"] = "SELECT count(*) FROM read_csv('data/no-such-sample.csv')"
    path = write_cases(os.path.join(tmp, "sample2"), cases)
    expect_fail("a missing sample file fails", runner.run_cases_file(path, sql_only=True, inventory=None),
                "FX-S1", "no-such-sample")


def quiet_main(argv):
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = runner.main(argv)
    return code, buf.getvalue()


def test_guides_and_sections(tmp):
    groot = os.path.join(tmp, "guides")
    # Case 2 needs a new database: the table of case 1 must not exist there.
    write_cases(os.path.join(groot, "01"), [
        case("G-MAKE", "SELECT 1 AS x", rows=[[1]]),
        case("G-FRESH", "SELECT * FROM crm.Customer_that_is_not_there", error="does not exist"),
    ])
    code, out = quiet_main(["--guide", "01", "--guides-root", groot])
    expect_pass("a guide runs (SQL only)", [] if code == 0 else [f"exit {code}:\n{out}"])

    # --show prints the SQL of each case, its rows, and the text of an expected error.
    code, out = quiet_main(["--guide", "01", "--guides-root", groot, "--show"])
    shown = code == 0 and "SELECT 1 AS x" in out and "Result (1 row)" in out and "Error:" in out
    expect_pass("--show prints the SQL, the rows and the error", [] if shown else [f"exit {code}:\n{out}"])
    code, out = quiet_main(["--guide", "01", "--guides-root", groot])
    expect_pass("no SQL is printed without --show", [] if "SELECT 1 AS x" not in out else [out])

    # A table that one case creates must not exist in the next case.
    write_cases(os.path.join(groot, "02"), [
        case("G-A", "CREATE TABLE only_in_a(x INTEGER)", row_count=0),
        case("G-B", "SELECT * FROM only_in_a", error="only_in_a"),
    ])
    code, out = quiet_main(["--guide", "02", "--guides-root", groot])
    expect_pass("each guide case gets a fresh database", [] if code == 0 else [f"exit {code}:\n{out}"])

    code, out = quiet_main(["--guide", "09", "--guides-root", groot])
    expect_fail("a missing guide folder fails", [out] if code == 1 else [], "no cases file", "FAIL guide 09")

    os.makedirs(os.path.join(groot, "03"))
    code, out = quiet_main(["--guide", "03", "--guides-root", groot])
    expect_fail("a guide folder with no case file fails", [out] if code == 1 else [], "no cases file")

    write_cases(os.path.join(groot, "04"), [])
    code, out = quiet_main(["--guide", "04", "--guides-root", groot])
    expect_fail("an empty case file fails", [out] if code == 1 else [], "empty 'cases'")

    code, out = quiet_main(["--guide", "all", "--guides-root", groot])
    expect_fail("--guide all fails when one folder fails", [out] if code == 1 else [], "FAIL guide 03", "PASS guide 01")

    try:
        quiet_main(["--guide", "all", "--guides-root", os.path.join(tmp, "no-guides")])
        code = 0
    except SystemExit as stop:
        code = stop.code
    expect_pass("--guide all with no guide folder is an error", [] if code == 2 else [f"exit {code}, expected 2"])

    # A new course section needs no change to the runner.
    croot = os.path.join(tmp, "course")
    write_cases(os.path.join(croot, "capstone"), [case("C-ONE", "SELECT 2 AS two", rows=[[2]])])
    code, out = quiet_main(["--course", "capstone", "--course-root", croot, "--sql-only"])
    expect_pass("--course runs any section with a cases.json", [] if code == 0 else [out])

    # --all prints one result line for each unit: chapters, sections and guides.
    good = os.path.join(tmp, "allguides")
    write_cases(os.path.join(good, "01"), [case("G-ONE", "SELECT 1", row_count=1)])
    with tempfile.TemporaryDirectory() as empty:
        code, out = quiet_main(["--all", "--cases-root", empty, "--course-root", croot, "--guides-root", good])
    lines = [ln for ln in out.splitlines() if ln.startswith(("PASS ", "FAIL "))]
    wanted = ["FAIL chapter %02d" % n for n in range(15)] + ["PASS course capstone", "PASS guide 01"]
    expect_pass("--all gives one result line for each unit",
                [] if lines == wanted else [f"lines: {lines}"])


def test_reuse(tmp):
    from exercises.env import load as loader

    guides = os.path.join(tmp, "reuse-guides")
    write_cases(os.path.join(guides, "01"), [
        case("R1", "SELECT count(*) FROM crm.Customer", rows=[[508]]),
        case("R2", "SELECT count(*) FROM crm.NormalizedCustomer", rows=[[508]]),
    ])
    with patch.object(loader, "load", wraps=loader.load) as loads:
        code, out = quiet_main(["--guide", "all", "--guides-root", guides])
        expect_pass("one guide seed loads once for multiple cases",
                    [] if code == 0 and loads.call_count == 1 else [out, str(loads.call_count)])
        code, out = quiet_main(["--guide", "01", "--guides-root", guides, "--case", "missing"])
        expect_pass("unknown guide case does not load data",
                    [] if code == 1 and loads.call_count == 1 and "no case missing" in out else [out])

    with patch.object(runner.tempfile, "TemporaryDirectory", side_effect=OSError("no temporary directory")):
        fallback = runner._GuideSeed()
        try:
            con = fallback.connect()
            try:
                count = con.execute("SELECT count(*) FROM crm.Customer").fetchone()[0]
            finally:
                con.close()
            expect_pass("guide load falls back when temp allocation fails", [] if count == 508 else [str(count)])
        finally:
            fallback.close()

    data_dir = os.path.join(tmp, "custom data")
    shutil.copytree(os.path.join(REPO, "data"), data_dir)
    seed = runner._GuideSeed()
    try:
        try:
            seed.connect(data_dir=os.path.join(tmp, "missing data"))
            failed = False
        except Exception:
            failed = True
        first = seed.connect(data_dir=data_dir)
        second = seed.connect(data_dir=data_dir)
        try:
            first.execute("DELETE FROM crm.Customer")
            unchanged = second.execute("SELECT count(*) FROM crm.Customer").fetchone()[0] == 508
            variable = second.execute("SELECT getvariable('data_dir')").fetchone()[0] == os.path.abspath(data_dir)
            expect_pass("failed seed retries and clones remain isolated with custom data",
                        [] if failed and unchanged and variable else ["retry, isolation or variable failed"])
        finally:
            first.close()
            second.close()
    finally:
        seed.close()

    edit_customer_state(os.path.join(data_dir, "customers.csv"), "NJ")
    fresh_seed = runner._GuideSeed()
    try:
        con = fresh_seed.connect(data_dir=data_dir)
        try:
            ca = con.execute("SELECT count(*) FROM crm.Customer WHERE state = 'CA'").fetchone()[0]
        finally:
            con.close()
        baseline = runner._GuideSeed()
        try:
            con = baseline.connect()
            try:
                original_ca = con.execute("SELECT count(*) FROM crm.Customer WHERE state = 'CA'").fetchone()[0]
            finally:
                con.close()
        finally:
            baseline.close()
        expect_pass("new guide seed refreshes edited CSV", [] if ca == original_ca - 1 else [str((ca, original_ca))])
    finally:
        fresh_seed.close()

    # Two real inventoried chapters share one read in a main invocation.
    with patch.object(runner, "CHAPTERS", ["00", "05"]), \
            patch.object(runner, "read_inventory", wraps=runner.read_inventory) as reads:
        with tempfile.TemporaryDirectory() as empty:
            code, out = quiet_main(["--all", "--sql-only", "--course-root", empty, "--guides-root", empty])
        expect_pass("inventory reads once for an invocation",
                    [] if code == 0 and reads.call_count == 1 else [out, str(reads.call_count)])
        code, out = quiet_main(["00", "--sql-only"])
        expect_pass("inventory reads again in a new invocation",
                    [] if code == 0 and reads.call_count == 2 else [out, str(reads.call_count)])


def main():
    with tempfile.TemporaryDirectory(prefix="fuzzy runner ") as tmp:
        test_fixture(tmp)
        test_expectations(tmp)
        test_notebook_failures(tmp)
        test_edited_csv_changes_result(tmp)
        test_caption(tmp)
        test_error_text(tmp)
        test_sample_file(tmp)
        test_guides_and_sections(tmp)
        test_reuse(tmp)
    test_missing_cases()
    if FAILURES:
        print(f"\n{len(FAILURES)} check(s) failed: {', '.join(FAILURES)}")
        return 1
    print("\nall checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
