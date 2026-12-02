# Final audit (step 61-audit)

Date: 2026-12-02. The auditor is an operator model (an AI agent with full tools), not a person. It acted as a stranger on Linux (WSL2, Docker with the image of this branch, a fresh Python 3.12 virtual environment). It did not use macOS or Windows. The checkout was a clean clone of the branch `plan/container-course` at `7cc0e19`, in a temporary folder outside any repository.

## 1. Clean clone, container path

Followed `docker/README.md` command by command: build, shell, first query, CSV edit, `fuzzy-reset`, `fuzzy-check`, Jupyter.

- The build command ran as written (the layers were cached, so the first-build time of the README, a few minutes and 860 MB, was not measured).
- The first query gave CA 72, NJ 52, NY 46. After the `sed` edit it gave CA 71, NJ 53. After `fuzzy-reset` it gave 72 and 52 again.
- `fuzzy-check` with the edit in place failed 4 of 33 units (chapters 00, 01, 02 and 14), as the README says it can. After `fuzzy-reset` it passed: `all 33 passed`, in about 30 s.
- Jupyter started with the documented command. From the host, `http://127.0.0.1:8888/lab?token=...` and the contents URL of `03-Names-Names-Names.ipynb` both gave HTTP 200. The port listened on 127.0.0.1 only.
- The interactive `duckdb` program started in a terminal.

Findings (3), all repaired in `docker/README.md`:

1. The README said `fuzzy-check` ends with `all 18 passed`. The real line is `all 33 passed` (15 chapters, 4 course sections, 14 guides). A reader who counts would think that something was missing. Repaired. The time is now "about a minute".
2. In a terminal that does not answer its color query, `duckdb` 1.5.6 waits 5 seconds and prints "Timeout trying to read terminal background color ... Please file an issue". The query still works. The README did not say so. Repaired with a note and the `-dark-mode` / `-light-mode` options.
3. The README assumed that a new reader has the repository, Docker running and a terminal in the right folder. Repaired with one sentence (Docker Desktop must be running; clone or unzip; open the terminal in that folder).

## 2. Clean clone, native path

New virtual environment, `exercises/env/requirements-notebook.txt`. The first query of `exercises/README.md` gave CA 72, NJ 52, NY 46. `python3 exercises/test_load.py`: all checks passed. `python3 exercises/run.py 03`: all cases ok, notebook ran, PASS. Findings: 0.

## 3. Zip only

`Course/Lab-Files-For-Students.zip` (24 files) unzipped to an empty folder (with Python's `zipfile`, since the host has no `unzip` program; a reader on Linux may need `python3 -m zipfile -e` or to install `unzip`). Only the `duckdb` program of the image ran, with only that folder mounted read-only and no network. There is no `truth.csv` and no solution file in the zip. The setup script, the first lab (`02a`) and the start of the capstone lab (`18a`: load, list of 41 rows, exact match 8) ran without error.

Findings (2), repaired:

1. 13 of the lab files (and the setup script) told the reader to run `Course/00-Setup-Scripts.sql`. That path does not exist in the zip; the file is at `Course/Lab-Files-For-Students/00-Setup-Scripts.sql`, which exists in both the repository and the zip. Repaired in the 13 student files and in both copies of the setup script (a check requires them to be equal). The zip was rebuilt.
2. `data/capstone/README.md` (inside the zip) describes `truth.csv` without saying that the zip does not have it. Repaired.

## 4. Guides

Three guides from different parts of the book: 03 (names), 08 (bad characters), 12 (pipeline).

- Guide 03. Trace: the values of rows 427 and 430 (`Snedley` and `Snedley, Jr.`, phones ending 0956 and 0957) and each of the four steps were computed independently, outside the case runner, and equal the table. The pair counts (strict 3, normalized 6, Soundex 6) were recomputed with my own join. All four exercises were done in the container, including the CSV edit (key `SnedleyJr`) and the 9001 row (keys `Garcia` against `GarciaLopez`). The answers equal the container.
- Guide 08. Trace: lengths 8 and 9, code points 77 and 9, `trim` keeps the TAB (9), the repair gives 8. All five exercises were done: the plain join gives 2 and the repaired join 5; with a TAB in front of Blanche the plain count is 1; `trim` removes 17 of the 31 space-like characters; the curly apostrophe gives false, false, false, true; the ZIP `07009` becomes `7009`; the import has 0 real NULLs and 3 text NULLs, then 3 with `nullstr`. All equal the answers.
- Guide 12. Trace: both addresses cut to `443ArroyoR`, both ZIPs to `87740`, company, phone, email and the score 8 were recomputed by hand; the 3 candidates (customers 427, 428, 429) agree with the case. Exercise counts (1 to 0, 2 to 1, 0, 1 and 19, 7 and 27) are the passing cases of the gate; I did not repeat each by hand.
- The other 11 guides: every file, case ID and link that they name exists (`check_guides.py --all`, plus my own scan for paths in code spans: 0 missing). The `sed` command of guide 01 was run in the container and edits the intended row.

Findings (3), repaired:

1. The guides did not agree on how to run a case. Guide 03 never said. Twelve guides and 14 answer files said `python3 exercises/container.py exec -- ...`, which a reader inside the container shell can not run (there is no Docker there; `docker/README.md` calls that command a tool for people who work on the book). Repaired in all 14 guides and 14 answer files: run `python3 exercises/run.py --guide NN` in the container shell, it prints `ok`, the SQL is in `cases.json`. Guides 10 and 14 hit the 2200-word limit, so a few words were cut there.
2. Guide 03, exercise 3 said that "the edited file" has a row 9001. The practice copy has none, so the exercise could not be done as written by hand. Repaired: it now says how to add the row.
3. No answer is visible in any guide outside the trace tables, whose last column the guide tells the reader to cover.

## 5. Semantics

Scope: all 455 chapter cases (the listed ones in `container.md` are a subset), before (`git show main:`) and after. Expected results changed: 0. SQL changed: 2 (`NB09-C028-B1` and `NB09-C028-B2`: `student` became `reader` inside example paths; the expected result is the same). Cases added: 1 (`NB08-C001-B1-bytes`, a byte count of the import file). Code cells changed: 3 (a figure caption in chapter 00, the added case call in chapter 08, and the two path cells of chapter 09 through the case file). Markdown cells with changed numbers: 2 (chapter 01, two predict-then-run lists turned into a sentence; the numbers removed are the list numbers). The lesson is the same in every case; no changed expected result needs a reason. Findings: 0.

## 6. Capstone

- The student lab file `18a-Lab-Capstone.sql` gives no weight and no answer, and does not read `truth.csv` (also checked by `exercises/course/capstone/check_files.py`: all checks passed).
- The reference solution, run by hand with a threshold of 85, reports found 29, missed 0, false 0. This is what case `CAP-03` reports and what the curriculum cites (29 of 29). The exact name match finds 8 of 29 (case `CAP-02`, and the 8 that the lab file printed from the zip).
- Dirty rows: all 41 rows are synthetic (example.com or `.test` email, `555` phone numbers, invented or copied from the synthetic customer file). No real company with a real address.

Finding (1), repaired: `docs/curriculum.md` said that `run.py --course capstone` "reports the found, missed and false matches" of the reader's work. It checks only the reference solution; the reader had no way to score their own result. Repaired: a check query (tested: 29, 0, 0, 0, 0 for the reference) is now in `data/capstone/README.md`, and the curriculum points to it and says that the zip can not run it.

## 7. Curriculum

Weeks 0 and 6 were followed as written. Week 0: container started, one query, a CSV edit, the changed result, `fuzzy-reset`, then `Course/Lab-Files-For-Students/00-Setup-Scripts.sql` (10 rows; in the zip too). It took minutes, so "a short week 0" holds. Week 6 (email, guide 05): the trace (`strpos` gives 7 and 0), exercises 1 to 4 and their answers agree with the container. All 50 links of `docs/curriculum.md` open an existing file, and the code cell counts of all 15 chapters equal the numbers in the table. The claim of about 6 hours a week can not be checked by a model and the curriculum says that no reader was timed. Findings: 0 beyond the capstone check query (section 6).

## 8. Hygiene

`git diff --stat main..HEAD`: 239 files. No `/home/<name>` or `C:\Users\<name>` path other than `reader` in an added line (one note in `exercises/verification.md` that mentioned the old author path is reworded), no secret, no database file, build folder, log or page image added. The `.vs` files and the checkpoint files that the baseline tracked are deleted. The only binaries added are the six book files and the rebuilt student zip (that existed). `.dockerignore` and `.gitignore` are sensible. No check reads `plans/container-course/`: the matches are two docstrings (`exercises/check_voice.py`, `study-guides/check_guides.py`) and the plan index, so the move to `plans/archive/` breaks no check. `scripts/check_plan.py` already skips `archive`.

## What was repaired

- `docker/README.md`: the unit count, the time, a prerequisite sentence, the terminal color note.
- 14 study guides and 14 answer files: how to run a case; guide 03 exercise 3; a few words cut in guides 10 and 14.
- 14 lab files and 2 setup copies: the path of the setup script; `Course/Lab-Files-For-Students.zip` rebuilt.
- `data/capstone/README.md` and `docs/curriculum.md`: the capstone check.
- `exercises/verification.md`: the old note on tracked files, the sizes and page count of the rebuilt files (study guides 98 pages), this record in the list.
- The six book files rebuilt with `python3 book/build.py`. The book files are unchanged in content (the book EPUB was restored to the committed bytes, since a rebuild changes only the zip time stamps). `python3 book/build.py --check` passes.

## Final gate

The gate of step `60-verify`, run again after the last repair: see the line "Gate" below.

Gate: passed 2026-12-02 (all 16 commands).

## Open items for the owner

1. The runner prints only `ok` for a guide case. A reader who must "read both" results (guide 03, exercise 4) has to copy the SQL from `cases.json`. A `--show` option of `exercises/run.py` that prints the rows would help. This is a tool change, so I did not make it.
2. A reader who has only the student zip can not score the capstone: `truth.csv` is left out on purpose. Decide whether a self-check (for example the hash of the answer, or a short key) should ship in the zip.
3. The archival `Setup/Docker/` folder still has a path with the author's home folder (`docker-compose.yml`), a SQL Server SA password and old Jupyter tokens in `notes.txt` files. They come from the baseline, not from this plan. The tokens are for stopped local servers. Decide whether to remove them.
4. The first-build time and download size in `docker/README.md` (a few minutes, 860 MB) were not measured in this audit, since the layers were cached.
5. macOS and Windows hosts were not run by the auditor; their results are those of `ci-evidence.md`.
6. The author has not read the added text; the voice is an imitation (see `voice-review.md`).

approved-on: 2026-12-02
