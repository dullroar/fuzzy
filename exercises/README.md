# Exercises: load the CSVs in DuckDB

Change a field in a CSV file, load the files in DuckDB, and run a query to see which result changes.
You need no database server, DSN, container or account. You need a network only to install the software.

## The container is the reference environment

The container in [docker/README.md](../docker/README.md) is the reference environment for this book. A
result in a case file (`exercises/cases/`) is the result in the container. If your native result is
different, run the same query in the container and trust that result. The native instructions below
stay valid.

## What loads

`sql/setup/01-tables.sql` reads the files in `data/` and makes the tables.
`sql/setup/02-views.sql` makes the views. See `data/README.md` for the files.

| Object | Source |
| --- | --- |
| `crm.Customer` | `data/customers.csv` (508 rows) |
| `dbo.PotentialMatches` | `data/incoming_customers.csv` (34 rows, with an `incoming_id` column) |
| `ref.PostalAbbreviations` | `data/postal_abbreviations.csv` (51 rows) |
| `staging.ImportCustomer` | `data/import_customers.csv` (34 rows, NULL spelled `NULL`) |
| `course.Customer`, `course.MarketingList` | `data/course_customers.csv`, `data/course_marketing_list.csv` |
| `crm.NormalizedCustomer` (view) | `crm.Customer`, with renamed columns and digit-only phone numbers |
| `crm.CustomerCountByState` (view) | customers for each state, with `0` for states with none |

ZIP codes and phone numbers are text, so leading zeros stay. An empty CSV field is NULL.

## Set up

Use Python 3.9 or later. Run these commands once. The working directory for every command after
setup is the **repository root** (the folder with `data/` and `sql/`). The SQL uses paths relative
to it.

Linux and macOS:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r exercises/env/requirements.txt
```

Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r exercises/env/requirements.txt
```

If PowerShell blocks the activation script, run
`Set-ExecutionPolicy -Scope Process RemoteSigned` and try again.

That installs the `duckdb` Python package, which is all the terminal path and the Python path need.
To open the notebooks, or to run the lesson cases below with `exercises/run.py`, install the
notebook requirements instead (they include the first file):

```sh
python -m pip install -r exercises/env/requirements-notebook.txt
```

The `.venv` folder is ignored by Git. Keep it in the repository root, or put it elsewhere.

## Run a query now

### With Python (all platforms)

```sh
python -c "from exercises.env.load import connect; connect().sql('SELECT State, Total FROM crm.CustomerCountByState ORDER BY Total DESC LIMIT 3').show()"
```

Expected result (DuckDB draws it as a table with the columns `State` and `Total`):

```text
CA  72
NJ  52
NY  46
```

On Windows use `python` the same way. If the import fails, check that you are in the repository root.

### With the DuckDB command line program

Install version 1.1 or later from <https://duckdb.org/docs/installation/> (or `brew install duckdb`,
`winget install DuckDB.cli`). Check it with `duckdb --version`. Then, from the repository root:

```sh
duckdb
```

At the `D` prompt:

```text
.read sql/setup/01-tables.sql
.read sql/setup/02-views.sql
SELECT State, Total FROM crm.CustomerCountByState ORDER BY Total DESC LIMIT 3;
```

The result is the same three rows. The database is in memory. Close the program, and the tables are gone.
Run the two `.read` lines again to rebuild them from the CSVs. Run them again in one session to reload
after you edit a CSV: each table is rebuilt (`CREATE OR REPLACE`).

## Open a notebook

From the repository root, with the notebook requirements installed and the virtual environment active:

```sh
jupyter lab
```

Open `03-Names-Names-Names.ipynb` from the file list and run the cells from the top. The first code cell
loads the CSVs. The notebooks must run with the repository root as the working directory, so start
`jupyter lab` there. To run one notebook without a browser, and keep the result outside the repository:

```sh
jupyter nbconvert --to notebook --execute 03-Names-Names-Names.ipynb --output-dir ../fuzzy-notebook-output
```

The command stops with an error if a cell fails. The `Kernel is running over TCP without encryption`
warning is normal on a personal machine.

## Change a value and see the result

1. Copy the folder `data` to a new folder, for example `my data` (the name can have spaces).
2. In `my data/customers.csv`, change the `state` column of one customer from `CA` to `NJ`. For
   example, in the row with `id` 15 (Thaddeus Ankeny, ZIP 95678), change `,CA,` to `,NJ,`. Use a
   text editor, or a spreadsheet that saves plain UTF-8 CSV.
3. Reload from the copy. In Python:

   ```python
   from exercises.env.load import connect
   con = connect(data_dir="my data")
   con.sql("SELECT State, Total FROM crm.CustomerCountByState WHERE State IN ('CA', 'NJ')").show()
   ```

   In the DuckDB program, set the folder before the `.read` lines:

   ```text
   SET VARIABLE data_dir = 'my data';
   .read sql/setup/01-tables.sql
   .read sql/setup/02-views.sql
   ```

`CA` now shows 71 and `NJ` shows 53. Without `data_dir`, the SQL reads `data/`.

## The baseline

`exercises/baseline/` holds the original text of the book before the DuckDB edition. The checks read it through
`exercises/baseline.py`, so they need no Git history. It is not reader material. See `exercises/baseline/README.md`.

## Check the setup

```sh
python exercises/test_load.py
```

The test loads the CSVs, repeats the load, copies them to a path with spaces, changes one value and checks the
difference. If the `duckdb` program is on `PATH`, it also checks that it gives the same result as Python for the same
SQL. If not, it prints `skip` for that comparison only.

## Run the lesson cases

These commands need `exercises/env/requirements-notebook.txt` (see "Set up").

A lesson case has an ID, its inventory ID, the SQL a reader can edit, and the expected rows or
properties. The SQL is stored once, in `exercises/cases/NN/cases.json` (a course section uses
`exercises/course/<section>/cases.json`). The notebook shows and runs the same text. From the
repository root:

```sh
python3 exercises/run.py 03              # chapter 03: its SQL, then its notebook from a fresh kernel
python3 exercises/run.py --course review # one course section
python3 exercises/run.py --all           # chapters 00 to 14 and all course sections
python3 exercises/run.py 03 --case NB03-C012 --show  # one case, with its SQL and the rows it returns
```

The runner runs the SQL of each case on a new in-memory database and compares the result. Then it runs
the whole notebook from a fresh kernel, with the saved outputs cleared. It fails when:

- a case file is missing, or its SQL gives an error or a wrong result (the message shows the SQL, and
  the expected and actual rows);
- a case does not run in the notebook (add a cell with `case('ID')` at its teaching point);
- any other notebook cell fails.

The notebook copy and its outputs go to a scratch folder, and the runner removes it. Add `--keep` to
keep it. The exit code is 0 for a pass and 1 for a failure.

### Add cases for a chapter

Write `cases.json` as `exercises/notebook.py` describes. A notebook cell then reads:

```python
from exercises.notebook import start, case
start("03")          # once, in the setup cell
case("NB03-C012")    # shows the SQL, runs it, shows the result, and checks it
```

A case can expect `rows` (exact, or `"unordered": true` for ties), `columns`, `row_count`, or an
`error` for a lesson that must fail on purpose. Numbers match within 1e-9. NULL is `null`.

### Run one case by hand against a changed CSV

1. Copy `data/` to a new folder and edit a CSV in the copy (see "Change a value" above).
2. Run one case from its chapter against the copy:

   ```sh
   python3 exercises/run.py 03 --case NB03-C012 --data-dir "my data"
   ```

   `--case` runs the SQL only. Without `--case`, add `--sql-only` to skip the notebook. A changed
   CSV can make a case fail. That shows which result changed: compare the expected and actual rows.
3. Or run the SQL yourself in the DuckDB program, with the `SET VARIABLE data_dir` line from above,
   then paste the `sql` text of the case.

Check the runner itself with `python3 exercises/test_runner.py`.

## Platform verification

| Platform | Python binding | CLI program |
| --- | --- | --- |
| Linux (WSL2 Ubuntu 24.04) | Verified: `python3 exercises/test_load.py` passes with duckdb 2.0.1 | Verified: same test, `duckdb` 1.5 |
| Windows (native) | Not verified | Not verified |
| macOS | Not verified | Not verified |

The commands are the same on each platform except the virtual environment activation line.

## Optional environments

The direct DuckDB path above is the quick start. A container or a Windows Sandbox walkthrough is optional.
None exists yet. Any such file belongs in `exercises/env/`, must make the CSV copy visible inside the
environment and must run the same edited-row query with the same expected result.
