# Coverage of the review course section

Run the section with `python3 exercises/run.py --course review`. It runs each case in `cases.json` on a new
in-memory database, loaded from the CSV files in `data/`. Add `--data-dir "my data"` to load a changed copy.
Run `python3 exercises/course/review/check_files.py` to run each course file from empty state and to prove that
each case is word for word in its file.

A case ID is the tag, a dash, and the number of the statement in the file (the first statement is 00).
A statement that creates an object (`CREATE VIEW`, `CREATE TABLE`, `SET VARIABLE`) is in `setup` when a later file
needs it, and is a case with `row_count` 0 otherwise.

| Inventory ID | Tag | Cases |
| --- | --- | --- |
| `FILE:Course/00-Setup-Scripts.sql` | S00 | S00-00, 01, 02, 04, 06, 08 (the three CSV tables, the view and the two demo tables are in `setup`) |
| `FILE:Course/01-Review-SELECT.sql` | R01 | R01-00 to R01-05 |
| `FILE:Course/02-Review-JOIN.sql` | R02 | R02-00 to R02-02 |
| `FILE:Course/03-Review-CASE.sql` | R03 | R03-00, R03-01 |
| `FILE:Course/04-Review-CTEs.sql` | R04 | R04-00 to R04-05 |
| `FILE:Course/05-Review-SQL-Functions-Aggregate.sql` | R05 | R05-00 to R05-04 |
| `FILE:Course/06-Review-SQL-Functions-Dates.sql` | R06 | R06-00 to R06-04 |
| `FILE:Course/07-Review-SQL-Functions-Strings.sql` | R07 | R07-00 to R07-03 |
| `FILE:Course/08-Review-SQL-Functions-System.sql` | R08 | R08-00 to R08-03 |
| `FILE:Course/Lab-Files-For-Students/00-Setup-Scripts.sql` | A00 | A00-00 to A00-08 (the same file as the course script) |
| `FILE:Course/Lab-Files-For-Students/02a-Lab-SELECT-and-CTEs.sql` | A02 | A02-00, A02-01 (the reference queries; the exercises have `CHECK` lines) |
| `FILE:Course/Lab-Files-For-Students/04a-Lab-CASE-and-JOIN-.sql` | A04 | A04-00 (the reference query; the exercises have `CHECK` lines) |
| `FILE:Course/Lab-Files-For-Students/08a-Lab-SQL-Functions.sql` | A08 | A08-01 (the exercise has a `CHECK` line) |
| `FILE:Course/Lab-Solutions/02b-Lab-SELECT-and-CTEs-Solutions.sql` | B02 | B02-00 to B02-04 |
| `FILE:Course/Lab-Solutions/04b-Lab-CASE-and-JOIN-Solutions.sql` | B04 | B04-00 to B04-04 |
| `FILE:Course/Lab-Solutions/08b-Lab-SQL-Functions-Solutions.sql` | B08 | B08-01 to B08-05 |

The `ZIP:` bundle members and `Course/Lab-Files-For-Students.zip` are owned by step 23-book. They are not in this section.

Each student prompt has a `CHECK` line (a row count, or the expected columns). Each solution has an exact result in a case.
The student files do not show the answers.
`defects.md` has the defects and the dialect differences found while porting.
