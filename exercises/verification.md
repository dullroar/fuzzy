# Verification record

This file records what was run, where, and with which result. It does not claim more than was run.

## Hosts

| Host | Status | Python | DuckDB | Evidence |
| --- | --- | --- | --- | --- |
| Linux (WSL2 Ubuntu 24.04, kernel 6.6, x86_64) | Verified | 3.12.3 | Python package 2.0.1; `duckdb` program v1.5.6 | Commands below, run 2026-12-01 |
| Windows (native, GitHub runner `windows-2025-vs2026`) | Verified in CI (2026-12-02) | 3.12.10 | Python package 2.0.1 | `plans/container-course/records/ci-evidence.md`. The job ran the loader test, the runner test and `run.py --all` (33 units). The `duckdb` program was not installed there. |
| macOS (native, arm64, GitHub runner `macos-26-arm64`) | Verified in CI (2026-12-02) | 3.12.10 | Python package 2.0.1 | Same record and same three commands. The `duckdb` program was not installed there. |

The `duckdb` command line program reported `v1.5.6 (Variegata)` in the final audit.
Results belong only to the OS where DuckDB ran. A Windows host that runs a Linux container
counts as Linux.

## Linux results (2026-12-01)

All commands ran from the repository root of a clean worktree, with files from this repository only.

| Command | Result |
| --- | --- |
| `python3 exercises/check_inventory.py` | Pass. 811 baseline items covered by 817 rows (6 extra hypothesis rows). The self-test caught every removed row. |
| `python3 exercises/test_data.py` | Pass. Customers: 508 rows, 47 states, 0 non-ASCII values. |
| `python3 exercises/test_load.py` | Pass. All checks, including repeat load, reconnect, a copy with spaces in the path, and the CLI-equals-Python comparison. |
| `python3 exercises/test_runner.py` | Pass. Includes the check that `--all` fails when chapters are missing. |
| `python3 exercises/run.py --all` | Pass. 18 of 18 units: chapters 00 to 14 and the three course sections (generated, matching, review). 618 case lines reported `ok`. |
| `python3 exercises/check_book.py` | Pass. 8 of 8 checks, including 15 notebooks run from fresh kernels and a clean book build. |
| `python3 scripts/check_context.py` | Pass. |

The book build prints no markup note after the final audit.

### Edited-CSV demonstration

`test_load.py` repeats the demonstration from the README on a copy of `data/` at a path with spaces:
one customer changes from CA to NJ.

- CA drops by one (72 to 71). NJ rises by one (52 to 53). The row count is the same.
- The original `data/` is unchanged. The copy is the only file edited.
- The CLI result equals the Python result for the repository data and for the edited copy.

The copy is discarded after the test, so no restore step remains.

### Representative results

- Top three states by customer count: CA 72, NJ 52, NY 46.
- Customer ID 34 (Clive Snedley) has no master record. This is the expected unmatched row.
- ZIP codes stay text and keep leading zeros. Blank values load as NULL.

### Defect list

Counts from the final audit (rows of the `defects.md` files, header lines excluded):

| Files | Rows |
| --- | --- |
| `exercises/cases/00` to `14` | 118 |
| `exercises/course/generated`, `matching`, `review` | 13, 26, 28 (67) |
| Total | 185 |

An earlier version of this file said "182 rows" for the chapter files alone. That number was the chapter and
course rows together at the time (115 + 67). The audit added three rows (see "Semantics spot check").

Each row names a passing case, except five rows with a stated reason. Three name their cases in words, not in back
ticks (chapters 08, 11 and 14: the cases use the same IDs, or `CREATE OR REPLACE TABLE`). Two rows in chapter 10 have
no case on purpose: `--COMMIT;` cells that do nothing, and the SQL Server connection setup. `run.py --all` runs every
case, so each defect has a check that fails if it returns.

Hypotheses in the inventory (`H01` to `H06`). Each is resolved as follows:

| ID | Result | Evidence |
| --- | --- | --- |
| H01 | Not a book bug. The raw ZIP is an integer in the legacy seed. The CSV keeps five-digit text. | `test_data.py` (zip is five digits, some keep a leading zero), `data/README.md` |
| H02 | The import file spells NULL as the text `NULL`. The rule is written down. | `data/README.md`, `test_data.py` (`nullstr`) |
| H03 | Not a defect. The text says there is no right answer to lab 13. | `exercises/course/matching/defects.md` |
| H04 | Confirmed identical. All four Docker copies hold the same 508 rows as `Setup/Insert_USFakeDemoData.sql`. | New check in `test_data.py` |
| H05 | The student archive is compared byte for byte with its source folder. | `check_book.py` (labs and student archive) |
| H06 | Confirmed. `GETDATE()` examples use fixed dates now. | `exercises/cases/02/defects.md` row H06 |

## Final audit (2026-12-01)

An independent pass after the 24 steps. It covers reader setup, narrative, screenshots, semantics, defects, the course
labs and repository hygiene.

### Clean-clone reader replay (Linux)

`git clone` of the branch into a new folder, a new `python3 -m venv`, and `pip install -r exercises/env/requirements.txt`.
Only `duckdb` 2.0.1 was installed.

| Step | Result |
| --- | --- |
| Quick start typed in the `duckdb` program (`.read` twice, then the top-three query) | `CA 72`, `NJ 52`, `NY 46`. |
| Walkthrough: copy `data` to `my data`, change one customer from `CA` to `NJ`, `SET VARIABLE data_dir`, reload in the same session | `CA 71`, `NJ 53`. The same session first loaded `data/`, so the reload path is checked too. |
| Python one-liner | Same three rows. |
| `python3 exercises/test_load.py` | `all checks passed`. |
| `python3 exercises/run.py 03` in that venv | Failed: `No module named 'nbformat'`. The documented requirements did not include the notebook packages. |
| Course setup: `.read Course/00-Setup-Scripts.sql`, then a lab file | Worked. Running a lesson file before the setup file fails with `schema "course" does not exist`. |

Instructions that were wrong, missing or ambiguous, and the fix for each:

1. Missing: no requirements file for notebooks or `run.py`. Added `exercises/env/requirements-notebook.txt` (it includes
   the terminal requirements, then `pandas`, `ipykernel`, `jupyterlab`, `nbformat`, `nbclient`). After installing it,
   `python3 exercises/run.py 03` passed in the same venv.
2. Missing: how to open a notebook. `exercises/README.md` now has "Open a notebook" (`jupyter lab` from the repository
   root, and a `jupyter nbconvert --to notebook --execute` command). The `nbconvert` command ran notebook 03 in the
   fresh venv and wrote its copy outside the clone.
3. Ambiguous: "change the `state` of a customer" gave no example row. It now names the row with `id` 15.
4. Ambiguous: the expected result showed bare rows, while DuckDB draws a table. The text now says so.
5. Missing: the CLI minimum version (`getvariable()` needs DuckDB 1.1). Stated.
6. Missing: how to run a course script, and that a student needs the repository, not only the zip file.
   `Course/README.md` now has the commands.
7. `.venv/` (the folder the setup creates) showed up as untracked in the clone. Added to `.gitignore`, with `*.duckdb`.
8. The root `README.md` did not say that `check_book.py` needs `jupyter-book` 1.x, or what the root `requirements.txt` is.
   Both are stated now.

### Narrative review against the baseline snapshot in `exercises/baseline/` (spec R1)

Markdown compared as paragraphs (blank-line separated, fenced blocks kept whole), in order, for the 15 root notebooks.
Cells were split and merged by the plan, so a cell-by-cell comparison over-counts changes.

| Notebook | Original paragraphs | Kept verbatim | Rewritten | Removed | Added |
| --- | --- | --- | --- | --- | --- |
| 00 Preface | 121 | 111 | 10 | 0 | 8 |
| 01 SELECT Review | 104 | 104 | 0 | 0 | 9 |
| 02 Function Junction | 184 | 179 | 5 | 0 | 61 |
| 03 Names | 110 | 110 | 0 | 0 | 23 |
| 04 Location | 63 | 63 | 0 | 0 | 26 |
| 05 Email | 18 | 18 | 0 | 0 | 16 |
| 06 Phone Numbers | 35 | 35 | 0 | 0 | 15 |
| 07 Dates | 34 | 34 | 0 | 0 | 18 |
| 08 Bad Characters | 68 | 64 | 4 | 0 | 28 |
| 09 Orthogonal Data | 84 | 84 | 0 | 0 | 21 |
| 10 The Big Score | 90 | 90 | 0 | 0 | 26 |
| 11 Data Quality | 63 | 63 | 0 | 0 | 15 |
| 12 Tying It All Together | 89 | 89 | 0 | 0 | 32 |
| 13 Code Is Data Too | 135 | 135 | 0 | 0 | 28 |
| 14 Data Model | 13 | 13 | 0 | 0 | 12 |

All 19 rewritten paragraphs were read. Preface (10 paragraphs): the `sys.databases` and `TOP` / `DATEPART` passages,
the SQL comment examples and the sentence that said the author chose T-SQL. These are the SQL Server to DuckDB change
and its setup, class (a) or (b). Chapter 02 (5): table and column names, `TRY_PARSE` to `TRY_CONVERT`, the `@FullName`
sentence and one broken sentence, each tied to a defect row, class (a). Chapter 08 (4): the two import wizard
screenshots replaced by runnable cells, class (b). Class (c), not justified: none found, so no cell was restored.
One open question for the owner: a removed sentence about a result caption (preface). The preface sentence about
the choice of T-SQL was restored to the first person of the author after this review.

Chapter headings: every original heading is still there, in the original order. Added headings are
"How to run the examples" (and three others of the same kind). `_toc.yml` is unchanged from the baseline
(Dates before Email). `index.md` keeps the title, byline and copyright and gains a "Run the examples" section.
`LICENSE`, the favicon and all 8 image files are still present. `MeOnEastSpanishPeak.jpg` was not referenced by any
root notebook at the baseline either (only by the archival Docker setup).

### Screenshots and saved displays

- Instructional images at the baseline: 2 (`ImportWizard.png`, `SSMSImportWizard.png`, chapter 08 cell 1, inventory
  `NB08-C001-F1`, `NB08-C001-F2`). Each has a runnable replacement at the same point: `DESCRIBE` over `read_csv` on
  `exercises/cases/08/wizard_sample.csv` and the `all_varchar` round trip, with an input to change (`60601` to `6060A`,
  `02134` to `00501`) and an observable answer (the type column, the lost leading zero). Cases `NB08-C001-F1`,
  `NB08-C001-F1-zero`, `NB08-C001-F2`.
- Other image files (6): `CustomersByStateChart.png`, `ResultSet.png`, `Sample Code Cell and Output.png`,
  `Screenshot from 2023-01-29 20-22-01.png`, `MeOnEastSpanishPeak.jpg` (unreferenced illustrations) and `favicon.ico`.
  They stay as they are.
- Saved result displays: 208 `html-table` outputs in the baseline notebooks (192 instructional `nb-display` rows plus
  16 marked intentional-bad-candidate). Each follows an SQL cell that has a case, and the case holds the expected rows.
  Gaps: none. 68 baseline SQL cells have no case of their own. All are comment-only cells (`--COMMIT;`) or `DROP ... IF
  EXISTS` statements whose saved output was an empty table. 
- No attachments (`attachment:` images) existed in the baseline notebooks.

### Semantics spot check

38 lesson queries were compared (baseline T-SQL, saved baseline output, DuckDB query, expected rows) in chapters 02, 03,
04, 05, 06, 07, 08, 09, 10, 11, 12 and 13. They covered string functions (`LEFT`, `RIGHT`, `TRANSLATE`, `REPLACE`,
`PATINDEX`, `CHARINDEX`), dates (`DATEPART`, `DATEDIFF`, `ISDATE`, `CONVERT` styles), collation and invisible characters,
`SOUNDEX`, `ISNUMERIC`, XML and JSON, generated SQL, scoring with `STRING_AGG` and `HASHBYTES`, and the ZIP cut.
`NB03-C020/C023/C026/C011/C045`, `NB07-C002/C008/C019/C022/C025/C034`, `NB08-C006/C012/C028/C040/C061`,
`NB13-C013/C031/C039/C068`, `NB10-C020/C035/C040/C090`, `NB11-C053`, `NB04-C015/C025`, `NB05-C011`, `NB06-C014`,
`NB09-C032`, `NB12-C030`, `NB02-C036/C050/C094/C107/C139/C158/C164`.

- Same lesson, same result as the saved output: 31.
- A recorded, explained difference (dialect, a fixed date, the SQL Server `DATETIME` rounding, an MD5 key): 7.
- Errors found and fixed: 3.
  1. `NB02-C164`, `NB02-C161`: SQL Server calls `-`, `.`, `+`, `$`, `£`, `,` and `$100.00` numeric. DuckDB does not, and
     no defect row said so. The comment for `,` ("is numeric, because Europe") contradicted its row (`false`).
     Fixed the comment and added a defect row.
  2. `NB08-C061`: the original paragraph after the query asks why the first row shows `1900-01-01`. DuckDB shows `NULL`.
     Added a **DuckDB:** note ahead of that paragraph and a defect row.
  3. `NB13-C039`: the generator reads `crm.Customer` where the original read `staging.PossibleData` (a table chapter 12
     leaves behind), so the first rows differ (`Abdallah` instead of `Brideau`). The lesson is the same. Added a defect row.
- Expected rows copied from a DuckDB print that contradicted the surrounding text: found once (item 1).

### Other audit findings and changes

- Course labs: 12 student files and 12 solution files. A diff of each pair shows that the student file keeps the given
  queries and the prompt, and the solution adds the answers. `run.py --course review`, `matching` and `generated` pass,
  each section's `check_files.py` passes, and every student and solution file is named in a `coverage.md` and a case.
  The student archive holds exactly the 12 current student files, with equal bytes.
- `_config.yml` had `allow_errors: false`, but Jupyter Book only warns and exits with 0 on a cell error (checked on a
  one-cell test book). Added `nb_execution_raise_on_error: true`, so the plain `jupyter-book build` exits with an error
  too. `check_book.py` scans the output for the same failure and fails on it.
- The book build printed a markup note for `00-Preface.ipynb` ("At least one body element must separate transitions").
  An added cell ended with `---` and the next original cell began with `---`. Removed the added line. The note is gone.
- The root `requirements.txt` was UTF-16. It is converted to UTF-8 with the same lines.
- New check: `test_data.py` confirms that the four Docker copies of the seed insert the same 508 rows (hypothesis H04).
- Not changed in this audit (baseline content): `.vs/slnx.sqlite`, `Course/.vs/slnx.sqlite` and a `.ipynb_checkpoints` folder in `Setup/`
  and `_static/`, and an example path in `09-Orthogonal-Data.ipynb` under a home folder of the author. The container-course plan later
  removed all of them (the `.vs` and checkpoint files are no longer tracked, and the example path now names `/home/reader/`).

## Final replay of the container course (2026-12-02)

Plan `container-course`, step `60-verify`. Each command of the step gate ran in order from a clean worktree of the branch. Every command passed. The commands that ran in the container used the image `fuzzy-container:exercises-6cf61dfecf2e`, which was already built.

| Command | Result |
| --- | --- |
| `python3 exercises/check_inventory.py` | Pass. 811 baseline items covered by 817 rows. |
| `python3 exercises/test_data.py` | Pass. 508 customers, 47 states, 0 non-ASCII values. |
| `python3 exercises/test_load.py` | Pass. All checks. |
| `python3 exercises/test_runner.py` | Pass. All checks, including `--all` fails when chapters are missing. |
| `python3 exercises/test_check_voice.py` | Pass. All checks. |
| `python3 exercises/check_voice.py --all` | Pass. 15 of 15 chapters. |
| `python3 study-guides/test_check_guides.py` | Pass. |
| `python3 study-guides/check_guides.py --all` | Pass. |
| `python3 study-guides/check_guides.py --curriculum` | Pass. |
| `python3 exercises/test_container.py` | Pass. All checks, including the read-only mount, the network block and any user id. |
| `python3 exercises/container.py exec -- python3 exercises/run.py --all` | Pass. 33 of 33 units, 962 case lines `ok`. |
| `python3 exercises/test_bundle.py` | Pass. All labs ran from the unzipped student folder alone. |
| `python3 exercises/check_ci.py` | Pass. |
| `python3 exercises/check_book.py` | Pass. 8 of 8 checks. |
| `python3 book/build.py --check` | Pass. 3 documents built and checked (book, study guides, curriculum). |
| `python3 scripts/check_context.py` | Pass. |

### The container

- Base image: `python:3.12.16-slim-bookworm`, pinned by digest in `docker/Dockerfile` (Debian 12).
- Python 3.12.16. DuckDB Python package 2.0.1. The `duckdb` program is v1.5.6 (Variegata).
- User: `reader`, uid 1000, gid 1000. It is not root.
- `run.py --all` in the container: 33 units (15 chapters, 4 course sections, 14 guides) and 962 case lines, all `ok`. The runner makes no network call. `test_container.py` checks that a network call fails without `--network`.

### Chapters

"Findings" is the count of rows in the table of host dependences in `exercises/cases/NN/container.md`. A chapter that has no table has 0 findings. "Samples" is the count of sample files in `exercises/cases/NN/`. "Reworded" is the count of added paragraphs that `exercises/cases/NN/voice.md` marks `reworded`. A chapter with no `voice.md` had no voice pass of its own, and a dash means that.

| Chapter | Findings | Samples | Reworded |
| --- | --- | --- | --- |
| 00 | 0 | 0 | 10 |
| 01 | 0 | 0 | 7 |
| 02 | 3 (all already repaired, defect H06) | 0 | - |
| 03 | 0 | 0 | - |
| 04 | 0 | 0 | - |
| 05 | 0 | 0 | 15 |
| 06 | 0 | 0 | 13 |
| 07 | 0 | 0 | - |
| 08 | 1 (the new case `NB08-C001-B1-bytes`) | 1 (`wizard_sample.csv`) | 28 |
| 09 | 2 (the example paths, R7b) | 0 | - |
| 10 | 0 | 0 | 25 |
| 11 | 0 (one case reads the clock and checks only the shape) | 0 | - |
| 12 | 0 | 0 | 31 |
| 13 | 0 | 0 | - |
| 14 | 0 | 0 | 10 |

The voice record of chapter 00 also lists 8 paragraphs as `kept`. They are the changed original paragraphs, not text to reword. Chapters 01, 05, 06, 08, 10, 12 and 14 list 1 to 3 `kept` paragraphs each.

The changes to the original paragraphs are in `docs/changes-to-original-text.md`: 1222 original paragraphs, 26 changed or removed (4 of them removed).

### The study guides

- 14 guides (`study-guides/01-select-review.md` to `14-data-model.md`), checked by `check_guides.py --all`.
- 324 guide cases. All pass in the container (`run.py --guide all`).
- Handoff files: one exists, `study-guides/cases/10/handoff.md`. It is open. It reports no defect in a case. It reports one weakness of chapter 10 for the owner to decide: a customer score that is built from the whole import table can mix points from different import rows. Customer 508 scores 5 in the chapter, and the best single import row gives 4 (cases `SG10-EX4-MIX`, `SG10-EX4-SOURCES`, `SG10-SC1-ZURCHER`). The chapter text and the guide stay as they are. The other 13 guides have no handoff file.

### The capstone

The reference solution (case `CAP-03`, `exercises/course/capstone/coverage.md`): found 29 of 29, missed 0, false 0 (no wrong customer, no `none` row, no `trap` row). The target is at least 26 found, no `none` row and at most 1 `trap` row.

### The six book files

The page counts are those of `plans/container-course/records/print-review.md`, except the study guides (97 became 98 pages) and the sizes of the study guides and the curriculum, which the final audit rebuilt (see `plans/container-course/records/final-audit.md`). `book/build.py --check` showed that the committed files equal a fresh build. The sizes are the byte sizes of the committed files.

| File | Pages | Size (bytes) |
| --- | --- | --- |
| `fuzzy-data-matching-with-sql.pdf` | 338 | 1481884 |
| `fuzzy-data-matching-with-sql.epub` | - | 331851 |
| `fuzzy-data-matching-with-sql-study-guides.pdf` | 98 | 351161 |
| `fuzzy-data-matching-with-sql-study-guides.epub` | - | 96761 |
| `curriculum.pdf` | 8 | 54202 |
| `curriculum.epub` | - | 11731 |

### The systems

From `plans/container-course/records/ci-evidence.md` (workflow `exercises`, 2026-12-02). All four jobs passed. Each job ran the loader test, the runner test and `run.py --all` (33 units).

| System | Result | Python | DuckDB package |
| --- | --- | --- | --- |
| Linux (native, ubuntu-26.04) | pass | 3.12.16 | 2.0.1 |
| macOS (native, arm64) | pass | 3.12.10 | 2.0.1 |
| Windows (native, Windows Server 2025) | pass | 3.12.10 | 2.0.1 |
| Container (on Linux) | pass | image pin | image pin |

CI found two defects on Windows, and both are repaired: a path print in `run.py`, and CRLF in a CSV file (`.gitattributes` has `*.csv -text`). No test was changed or skipped. The native jobs do not install the `duckdb` program.

This step ran the Linux host and the container only. The macOS and Windows rows are from the CI record, not from this run.

### Operator records

| Record | `approved-on` |
| --- | --- |
| `plans/container-course/records/voice-review.md` | 2026-12-01 |
| `plans/container-course/records/print-review.md` | 2026-12-02 |
| `plans/container-course/records/ci-evidence.md` | 2026-12-02 |
| `plans/container-course/records/final-audit.md` | 2026-12-02 |

### Still open

- The owner decisions of `plans/container-course/records/final-audit.md` (section "Open items").
- The owner has not read the added text (see `voice-review.md`). Voice is an imitation of the author.
- Chapter 10 handoff (above): the owner decides whether the weakness needs a change.
- The `duckdb` program on native macOS and Windows: not verified. Use the smoke test below.
- Publication of an image or of the books is out of scope for this plan.

## Reader paths

- CLI path: `exercises/README.md`, sections "Run a query now" and "Change a value and see the result". Typed into the
  `duckdb` program in the clean clone (see above).
- Notebook path: `check_book.py` runs all 15 notebooks from fresh kernels with saved outputs cleared. The documented
  `jupyter nbconvert --execute` command ran notebook 03 in the clean clone.
- Screenshots: see "Screenshots and saved displays".

## Copyable smoke test for an unverified host

Run this on the host, from the repository root. Do not run it from another folder.

Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r exercises/env/requirements.txt
python exercises/test_load.py
python -c "from exercises.env.load import connect; connect().sql('SELECT State, Total FROM crm.CustomerCountByState ORDER BY Total DESC LIMIT 3').show()"
```

macOS (Terminal):

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r exercises/env/requirements.txt
python exercises/test_load.py
python -c "from exercises.env.load import connect; connect().sql('SELECT State, Total FROM crm.CustomerCountByState ORDER BY Total DESC LIMIT 3').show()"
```

For the notebook requirements use `exercises/env/requirements-notebook.txt` in place of the file above.

Expected: `all checks passed` and the rows `CA 72`, `NJ 52`, `NY 46`. Record the OS version,
`python --version` and `python -c "import duckdb; print(duckdb.__version__)"` in the table above.

## Outstanding

- Windows and macOS runs: the Python path and the notebooks passed in CI (see "Final replay of the container course"). The `duckdb` command line program is verified only in the container and on the Linux host. The smoke test above is still the way to check it on a Windows or macOS host.
- No blocker for the Linux CLI path or the executed book.
- For the open items of the container course, see the end of the next section.
