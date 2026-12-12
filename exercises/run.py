#!/usr/bin/env python3
"""Run the lesson cases of a chapter from a terminal, and run its notebook from a fresh kernel.

Run me when: you change a lesson query, a CSV, a case file or a notebook.

    python3 exercises/run.py 03                  # one chapter: its SQL, then its notebook
    python3 exercises/run.py --all               # chapters 00 to 14, and every course section
    python3 exercises/run.py --course review     # one course section (any exercises/course/<name>/)
    python3 exercises/run.py --guide 03          # a study guide: SQL only, a new database per case
    python3 exercises/run.py --guide all         # every folder under study-guides/cases/
    python3 exercises/run.py 03 --case NB03-C012 # one case, SQL only
    python3 exercises/run.py 03 --data-dir "my data" --sql-only
    python3 exercises/run.py --guide 03 --show   # also print each query and its rows

For a chapter, the runner does two checks:

1. It runs the SQL of every case on a new in-memory database. It compares the result with the
   expected rows or properties.
2. It runs the whole notebook from a fresh kernel. It clears the saved outputs first. Any cell
   error fails. Every case ID must run in the notebook. The notebook copy and its outputs go to
   a scratch folder. The runner removes the folder at the end (use --keep to keep it).

A course section that is not in exercises/inventory.tsv (for example a new "capstone") sets
"inventoried": false at the top of its cases file. The runner then skips the inventory check.

A case can expect an error: "error": "text" in its expect object passes when the SQL fails and
the message holds the text (a substring, any case). A case can read a sample file: the SQL runs
with the repository root as the working folder, so write the path relative to the repository
root, for example read_csv('data/samples/example.csv').

The exit code is 0 when all checks pass and 1 when one fails.
"""
import argparse
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from exercises import notebook as nbmod  # noqa: E402
from exercises.notebook import CaseError, load_cases, run_case  # noqa: E402

CHAPTERS = [f"{n:02d}" for n in range(15)]
INVENTORY = os.path.join(HERE, "inventory.tsv")
GUIDE_ROOT = os.path.join(REPO, "study-guides", "cases")


def read_inventory(path):
    """Return {id: source file} from the inventory TSV."""
    ids = {}
    with open(path, encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split("\t")
        i_id, i_src = header.index("id"), header.index("source")
        for line in f:
            cells = line.rstrip("\n").split("\t")
            if len(cells) > max(i_id, i_src):
                ids[cells[i_id]] = cells[i_src]
    return ids


def check_inventory(data, inventory):
    problems = []
    notebook = os.path.basename(data.get("notebook") or "")
    for case in data["cases"]:
        inv = case["inventory"]
        if inv not in inventory:
            problems.append(f"{case['id']}: inventory ID {inv} is not in the inventory")
        elif notebook and inventory[inv] and inventory[inv] != notebook:
            problems.append(f"{case['id']}: inventory ID {inv} belongs to {inventory[inv]}, "
                            f"not to {notebook}")
    return problems


def show_case(case, columns, rows, error):
    """Print the SQL of a case and what it returned (the --show option)."""
    print("    SQL:")
    for line in str(case["sql"]).rstrip().split("\n"):
        print("      " + line)
    if error:
        print("    Error:")
        for line in str(error).rstrip().split("\n"):
            print("      " + line)
        return
    table = [[str(c) for c in (columns or [])]]
    table += [["NULL" if v is None else str(v) for v in row] for row in (rows or [])]
    widths = [max(len(r[i]) for r in table) for i in range(len(table[0]))] if table[0] else []
    print(f"    Result ({len(table) - 1} row{'' if len(table) == 2 else 's'}):")
    for n, row in enumerate(table):
        print("      " + "  ".join(v.ljust(w) for v, w in zip(row, widths)).rstrip())
        if n == 0:
            print("      " + "  ".join("-" * w for w in widths))


def run_sql(data, data_dir=None, only=None, fresh=False, show=False, *, fresh_connect=None):
    """Run the SQL of each case. Return a list of problems.

    The SQL runs with the repository root as the working folder, so a path in a case
    (for example a sample file) is relative to the repository root.
    With fresh=True each case gets a new in-memory database (a study guide case)."""
    from exercises.env.load import connect
    cases = data["cases"]
    if only:
        cases = [c for c in cases if c["id"] == only]
        if not cases:
            known = ", ".join(c["id"] for c in data["cases"])
            return [f"no case {only} in {data['path']}. Cases: {known}"]
    old = os.getcwd()
    os.chdir(REPO)
    try:
        con = None
        problems = []
        for case in cases:
            try:
                if con is None or fresh:
                    if con is not None:
                        con.close()
                        con = None
                    con = (fresh_connect or connect)(data_dir=data_dir)
                    nbmod.prepare(con, data)
            except Exception as err:
                return problems + [f"setup failed: {type(err).__name__}: {err}"]
            found, columns, rows, error = run_case(con, case)
            print(f"  {'FAIL' if found else 'ok  '} {case['id']}")
            if show:
                show_case(case, columns, rows, error)
            problems += found
        return problems
    finally:
        try:
            if fresh and con is not None:
                con.close()
        finally:
            os.chdir(old)


def _short(text, lines=12):
    text = re.sub(r"\x1b\[[0-9;]*m", "", text)  # remove terminal colors from the traceback
    parts = text.strip().splitlines()
    return "\n".join(parts[-lines:])


def run_notebook(data, data_dir=None, keep=False):
    """Run the notebook from a fresh kernel in scratch space. Return a list of problems."""
    import nbformat
    from nbclient import NotebookClient
    from nbclient.exceptions import CellExecutionError

    name = data["notebook"]
    source = name if os.path.isabs(name) else os.path.join(REPO, name)
    if not os.path.isfile(source):
        return [f"notebook {name} not found (looked at {source})"]
    scratch = tempfile.mkdtemp(prefix="fuzzy-run-")
    log = os.path.join(scratch, "cases.log")
    saved = {k: os.environ.get(k) for k in (nbmod.CASES_ENV, nbmod.LOG_ENV, nbmod.DATA_ENV, "PYTHONPATH")}
    problems = []
    try:
        nb = nbformat.read(source, as_version=4)
        for cell in nb.cells:  # a saved output cannot count as a result
            if cell.cell_type == "code":
                cell.outputs = []
                cell.execution_count = None
        os.environ[nbmod.CASES_ENV] = data["path"]
        os.environ[nbmod.LOG_ENV] = log
        os.environ["PYTHONPATH"] = REPO + (os.pathsep + saved["PYTHONPATH"] if saved["PYTHONPATH"] else "")
        if data_dir:
            os.environ[nbmod.DATA_ENV] = os.path.abspath(data_dir)
        else:
            os.environ.pop(nbmod.DATA_ENV, None)
        kernel = nb.metadata.get("kernelspec", {}).get("name", "python3")
        client = NotebookClient(nb, timeout=600, kernel_name=kernel, resources={"metadata": {"path": REPO}},
                                allow_errors=False)
        try:
            client.execute()
        except CellExecutionError as err:
            problems.append(f"{name}: a cell failed.\n{_short(str(err))}")
        except Exception as err:
            problems.append(f"{name}: the notebook did not run: {type(err).__name__}: {_short(str(err), 4)}")
        out = os.path.join(scratch, os.path.basename(name))
        nbformat.write(nb, out)
        ran = set()
        if os.path.isfile(log):
            with open(log, encoding="utf-8") as f:
                ran = {line.strip() for line in f if line.strip()}
        if not problems:
            for case in data["cases"]:
                if case.get("notebook", True) and case["id"] not in ran:
                    problems.append(f"{name}: case {case['id']} did not run. Add a cell "
                                    f"with case('{case['id']}') at its teaching point.")
        if keep:
            print(f"  scratch folder kept: {scratch}")
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        if not keep:
            shutil.rmtree(scratch, ignore_errors=True)
    return problems


def run_cases_file(path, data_dir=None, sql_only=False, only=None, keep=False, inventory=INVENTORY,
                   fresh=False, show=False, *, fresh_connect=None, inventory_snapshot=None):
    """Run one cases file. Return a list of problems."""
    try:
        data = load_cases(path)
    except CaseError as err:
        return [str(err)]
    problems = []
    if inventory and data.get("inventoried") is not False:  # a new section can opt out of the inventory
        snapshot = inventory_snapshot(inventory) if inventory_snapshot else read_inventory(inventory)
        problems += check_inventory(data, snapshot)
    problems += run_sql(data, data_dir, only, fresh, show, fresh_connect=fresh_connect)
    if not sql_only and not only and data.get("notebook") and not problems:
        print(f"  notebook {data['notebook']}")
        problems += run_notebook(data, data_dir, keep)
    return problems


class _GuideSeed:
    """Make isolated guide databases from one lazily loaded, private snapshot."""

    def __init__(self):
        self.temp = None
        self.path = None

    def connect(self, data_dir=None):
        import duckdb
        from exercises.env.load import connect, load

        if self.path is None:
            try:
                temp = tempfile.TemporaryDirectory(prefix="fuzzy-guide-")
            except OSError:
                return connect(data_dir=data_dir)
            path = os.path.join(temp.name, "seed.duckdb")
            try:
                seed = duckdb.connect(path)
                try:
                    load(seed, data_dir=data_dir)
                finally:
                    seed.close()
            except Exception:
                temp.cleanup()
                raise
            self.temp, self.path = temp, path
        con = duckdb.connect(":memory:")
        try:
            quoted_path = self.path.replace("'", "''")
            con.execute(f"ATTACH '{quoted_path}' AS fuzzy_seed (READ_ONLY)")
            con.execute("COPY FROM DATABASE fuzzy_seed TO memory")
            con.execute("DETACH fuzzy_seed")
            if data_dir is not None:
                con.execute("SET VARIABLE data_dir = ?", [os.path.abspath(data_dir)])
            return con
        except Exception:
            con.close()
            raise

    def close(self):
        if self.temp is not None:
            self.temp.cleanup()


def course_sections(root):
    if not os.path.isdir(root):
        return []
    return sorted(d for d in os.listdir(root) if os.path.isfile(os.path.join(root, d, "cases.json")))


def guide_folders(root):
    """Every folder under the guide cases root. A folder with no cases file fails when it runs."""
    if not os.path.isdir(root):
        return []
    return sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)))


def guide_file(guide, root=None):
    return os.path.join(root or GUIDE_ROOT, str(guide), "cases.json")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("chapter", nargs="?", help="chapter number, for example 03")
    ap.add_argument("--all", action="store_true",
                    help="run chapters 00 to 14, every course section and every guide folder")
    ap.add_argument("--course", metavar="SECTION",
                    help="run one course section: any folder under exercises/course/ with a cases.json")
    ap.add_argument("--guide", metavar="NN",
                    help="run the cases of study-guides/cases/NN/cases.json (SQL only, a fresh "
                         "in-memory database for each case), or 'all' for every guide folder")
    ap.add_argument("--course-root", default=None, help=argparse.SUPPRESS)
    ap.add_argument("--guides-root", default=None, help=argparse.SUPPRESS)
    ap.add_argument("--case", metavar="ID", help="run only this case (SQL only)")
    ap.add_argument("--data-dir", metavar="DIR", help="read the CSV files from this folder, not data/")
    ap.add_argument("--sql-only", action="store_true", help="skip the notebook")
    ap.add_argument("--show", action="store_true",
                    help="print the SQL of each case and the rows (or the error) that it returns")
    ap.add_argument("--keep", action="store_true", help="keep the scratch folder")
    ap.add_argument("--cases-root", default=None, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)

    croot = args.course_root or os.path.join(HERE, "course")
    groot = args.guides_root or GUIDE_ROOT
    targets = []  # (label, cases file, is a guide)
    if args.all:
        for ch in CHAPTERS:
            targets.append((f"chapter {ch}", nbmod.chapter_file(ch, args.cases_root), False))
        targets += [(f"course {s}", nbmod.course_file(s, croot), False) for s in course_sections(croot)]
        targets += [(f"guide {g}", guide_file(g, groot), True) for g in guide_folders(groot)]
    elif args.guide:
        names = guide_folders(groot) if args.guide == "all" else [args.guide.zfill(2) if args.guide.isdigit() else args.guide]
        targets += [(f"guide {g}", guide_file(g, groot), True) for g in names]
        if not targets:
            ap.error(f"no guide folder under {groot}")
    elif args.course:
        targets.append((f"course {args.course}", nbmod.course_file(args.course, croot), False))
    elif args.chapter:
        ch = args.chapter.zfill(2) if args.chapter.isdigit() else args.chapter
        targets.append((f"chapter {ch}", nbmod.chapter_file(ch, args.cases_root), False))
    else:
        ap.error("give a CHAPTER, --course SECTION, --guide NN or --all")

    seed = _GuideSeed()
    inventories = {}

    def inventory_snapshot(path):
        if path not in inventories:
            inventories[path] = read_inventory(path)
        return inventories[path]

    try:
        return run_targets(targets, args, seed, inventory_snapshot)
    finally:
        seed.close()


def run_targets(targets, args, seed, inventory_snapshot):
    failed = []
    for label, path, is_guide in targets:
        try:
            shown = os.path.relpath(path, REPO)
        except ValueError:  # Windows: the path is on another drive than the repository
            shown = path
        print(f"{label}: {shown}")
        if is_guide:  # SQL only, no inventory file, a fresh database for each case
            problems = run_cases_file(path, args.data_dir, True, args.case, args.keep, inventory=None,
                                      fresh=True, show=args.show, fresh_connect=seed.connect)
        else:
            problems = run_cases_file(path, args.data_dir, args.sql_only, args.case, args.keep, show=args.show,
                                      inventory_snapshot=inventory_snapshot)
        if problems:
            failed.append(label)
            print(f"FAIL {label}")
            for p in problems:
                print("  - " + p.replace("\n", "\n    "))
        else:
            print(f"PASS {label}")
    print()
    if failed:
        print(f"{len(failed)} of {len(targets)} failed: {', '.join(failed)}")
        return 1
    print(f"all {len(targets)} passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
