# Coverage of the generated course section

Run the section with `python3 exercises/run.py --course generated`. It runs each case in `cases.json` on a new
in-memory database, loaded from the CSV files in `data/`. Add `--data-dir "my data"` to load a changed copy.
Run `python3 exercises/course/generated/check_files.py` to run each course file from empty state, to prove that
each case is word for word in its file, and to test the solutions against new input.

A case ID is the tag, a dash, and the number of the statement in the file (the first statement is 00).
The cases run in the order of the file, so the CREATE statements of file 17a run before the INSERT statements of 17c.

| Inventory ID | Tag | Cases |
| --- | --- | --- |
| `FILE:Course/16-Code-XML.sql` | X16 | X16-00 to X16-02 |
| `FILE:Course/17-Code-SQL-Generating-SQL.sql` | G17 | G17-00 to G17-02 |
| `FILE:Course/17a-Code-Generated-CREATEs.sql` | G17a | G17a-00 to G17a-04 |
| `FILE:Course/17b-Code-Generated-SELECTs-For-Generating-INSERTs.sql` | G17b | G17b-00 to G17b-03 |
| `FILE:Course/17c-Code-Generated-INSERTs.sql` | G17c | G17c-00 to G17c-10 (ten INSERT statements, then the check of the copy) |
| `FILE:Course/Lab-Files-For-Students/16a-Lab-JSON.sql` | A16 | A16-00 (the reference query; the exercise has a `CHECK` line) |
| `FILE:Course/Lab-Files-For-Students/17d-Lab-Generating SQL.sql` | A17 | A17-00 (the reference query; the exercise has a `CHECK` line) |
| `FILE:Course/Lab-Solutions/16b-Lab-JSON-Solutions.sql` | B16 | B16-00, B16-01 |
| `FILE:Course/Lab-Solutions/17e-Lab-Generating SQL Solutions.sql` | B17 | B17-00, B17-01 |

The `ZIP:` bundle members and `Course/Lab-Files-For-Students.zip` are owned by step 23-book. They are not in this section.

Each student prompt has a `CHECK` line. Each solution has an exact result in a case.
The student files do not show the answers.

Files 17a, 17b and 17c are the output of the generator queries in file 17. `check_files.py` runs the generators and
compares their text with these files. It also tests the solutions against new input: a new JSON text, a changed
column name and an edited CSV (the generated INSERTs then rebuild `course.Customer` in `backup.Customer`).

`defects.md` has the defects and the dialect differences found while porting.
