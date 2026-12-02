---
gist: "Read me when: working on the CSV and DuckDB edition of the original Fuzzy notebooks."
---

# Fuzzy Data Matching with SQL, from a folder of CSVs

The numbered notebooks and Jupyter Book configuration are the authored book. Keep them and the existing TOC progression. The original setup spans SQL Server, ODBC, Docker and a PostgreSQL variant. Derive a portable teaching dataset from the original synthetic inputs, then migrate the examples one lesson at a time. Keep all work in this repo. The companion fuzzy-examples repo is outside this plan.

The [goal](./goal.md) gives the reader outcome. The [specification](./spec.md) defines the acceptance checks.

## Steps

| Step | Deliverable | Depends on |
| --- | --- | --- |
| [01-inventory](./steps/01-inventory.md) | Trace the book’s examples back to their inputs | Start here |
| [02-csv](./steps/02-csv.md) | Put the teaching data in editable CSV files | 01-inventory |
| [03-duckdb](./steps/03-duckdb.md) | Load the CSVs in DuckDB on a fresh machine | 02-csv |
| [04-runner](./steps/04-runner.md) | Execute the same lesson SQL in a notebook and a terminal | 03-duckdb |
| [05-chapter-00](./steps/05-chapter-00.md) | Start the preface with a live customer query | 04-runner |
| [06-chapter-01](./steps/06-chapter-01.md) | Replay the SELECT review | 04-runner |
| [07-chapter-02](./steps/07-chapter-02.md) | Translate the function examples | 04-runner |
| [08-chapter-03](./steps/08-chapter-03.md) | Match and split names | 04-runner |
| [09-chapter-04](./steps/09-chapter-04.md) | Compare locations and addresses | 04-runner |
| [10-chapter-07](./steps/10-chapter-07.md) | Interpret ambiguous dates | 04-runner |
| [11-chapter-05](./steps/11-chapter-05.md) | Compare email fields | 04-runner |
| [12-chapter-06](./steps/12-chapter-06.md) | Compare telephone numbers | 04-runner |
| [13-chapter-08](./steps/13-chapter-08.md) | Expose invisible characters | 04-runner |
| [14-chapter-09](./steps/14-chapter-09.md) | Compare independent pieces of evidence | 04-runner |
| [15-chapter-10](./steps/15-chapter-10.md) | Score candidate pairs | 04-runner |
| [16-chapter-11](./steps/16-chapter-11.md) | Measure data quality | 04-runner |
| [17-chapter-12](./steps/17-chapter-12.md) | Run the complete matching example | 04-runner |
| [18-chapter-13](./steps/18-chapter-13.md) | Run the code-as-data examples | 04-runner |
| [19-chapter-14](./steps/19-chapter-14.md) | Show the model from the live database | 04-runner |
| [20-course-review](./steps/20-course-review.md) | Port the review course labs | 05-chapter-00, 06-chapter-01, 07-chapter-02 |
| [21-course-matching](./steps/21-course-matching.md) | Port the matching course labs | 08-chapter-03, 09-chapter-04, 10-chapter-07, 11-chapter-05, 12-chapter-06, 13-chapter-08, 14-chapter-09, 15-chapter-10, 16-chapter-11, 17-chapter-12 |
| [22-course-generated](./steps/22-course-generated.md) | Port the generated course labs | 18-chapter-13 |
| [23-book](./steps/23-book.md) | Build the book with fresh kernels and publish the reader path | 05-chapter-00, 06-chapter-01, 07-chapter-02, 08-chapter-03, 09-chapter-04, 10-chapter-07, 11-chapter-05, 12-chapter-06, 13-chapter-08, 14-chapter-09, 15-chapter-10, 16-chapter-11, 17-chapter-12, 18-chapter-13, 19-chapter-14, 20-course-review, 21-course-matching, 22-course-generated |
| [24-verify](./steps/24-verify.md) | Follow both reader paths from clean checkouts | 23-book |

## Scheduling

After the loader and runner pass, notebook steps own separate files. Each course step waits for the chapters whose SQL it can reuse. Its student files and solutions have a single owner. Integration owns the shared TOC, configuration and archive. Use the environment documented by the loader step when running gates in a new worktree.

From the repository root with the sibling driver installed, run:

```sh
../ralph-looper/ralph-looper --repo . --plan csv-duckdb
```

## Loop environment

These facts are true for the machine that runs the loop. They are not reader requirements.

- `python3` on `PATH` is a virtual environment with `duckdb`, `jupyter-book` 1.x, `nbclient`, `nbformat`, `ipykernel`, `pandas`, `matplotlib`, `jupysql` and `duckdb-engine`. The `duckdb` CLI (1.5) and `docker` are on `PATH`. `zip` and `unzip` are not installed; use the Python `zipfile` module.
- You cannot install packages. If a package is missing, write its name under "Resume notes" and end with `blocked`.
- To run a tool that the shell rules refuse, put the command in a script file inside your `touches` and run it with `bash` or from `python3`.
- Record each reproduced defect in `defects.md` in your case directory (`exercises/cases/NN/defects.md` or `exercises/course/<section>/defects.md`), one table row for each defect: inventory ID, original location, failing input, expected behavior, passing case.
- If a shared file outside your `touches` (for example `exercises/run.py`, `exercises/notebook.py`, `sql/setup/`, `data/`, `exercises/inventory.tsv`) has a defect that stops your gate, do not change it. Write the file, the failing input and the necessary change under "Resume notes", commit, and end with `blocked`. The operator repairs shared files.
- Commit only source files. Do not commit `_build`, database files, executed notebook copies or logs.
