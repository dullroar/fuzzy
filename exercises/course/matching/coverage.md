# Coverage of the matching course section

Run the section with `python3 exercises/run.py --course matching`. It runs each case in `cases.json` on a new
in-memory database, loaded from the CSV files in `data/`. Add `--data-dir "my data"` to load a changed copy.
Run `python3 exercises/course/matching/check_files.py` to run each course file from empty state, to prove that
each case is word for word in its file, to test the `CHECK` lines of the labs, and to test the solutions against
new input (an edited CSV, new phone numbers, new collation values, new classification values).

A case ID is the tag, a dash, and the number of the statement in the file (the first statement is 00).
A statement that makes an object (`CREATE`, `INSERT`) expects its row count. The one statement that must fail
(`D12-04`, a collation conflict) expects its error text.
`build_cases.py` writes `cases.json` from the statements. Read its printed results before you use `--write`.

| Inventory ID | Tag | Cases |
| --- | --- | --- |
| `FILE:Course/09-Data-Names.sql` | D09 | D09-00, D09-01 |
| `FILE:Course/10-Data-Addresses.sql` | D10 | D10-00 to D10-03 |
| `FILE:Course/11-Data-Phone-Numbers.sql` | D11 | D11-00 to D11-03 |
| `FILE:Course/12-Data-Bad-Characters.sql` | D12 | D12-00 to D12-07 (D12-04 fails on purpose) |
| `FILE:Course/13-Fuzzy-Data-Quality.sql` | D13 | D13-00, D13-01 |
| `FILE:Course/14-Fuzzy-Orthogonal-Data.sql` | D14 | D14-00 to D14-03 |
| `FILE:Course/15-Fuzzy-Scoring.sql` | D15 | D15-00 to D15-03 |
| `FILE:Course/Lab-Files-For-Students/09a-Lab-Parsing-Names.sql` | A09 | A09-00 (the reference query; the exercise has `CHECK` lines) |
| `FILE:Course/Lab-Files-For-Students/10a-Lab-Parsing-Addresses.sql` | A10 | A10-00 (the reference query; the exercise has a `CHECK` line) |
| `FILE:Course/Lab-Files-For-Students/11a-Lab-Parsing-Phone-Numbers.sql` | A11 | A11-00, A11-01 (the data and its listing) |
| `FILE:Course/Lab-Files-For-Students/12a-Lab-COLLATE.sql` | A12 | A12-00 to A12-02 (the table and its row) |
| `FILE:Course/Lab-Files-For-Students/14a-Lab-Orthogonal-Data.sql` | A14 | A14-00, A14-01 (the data and its listing) |
| `FILE:Course/Lab-Files-For-Students/15a-Lab-Scoring.sql` | A15 | A15-00 to A15-02 (the reference queries and the full match) |
| `FILE:Course/Lab-Solutions/09b-Lab-Parsing-Names-Solutions.sql` | B09 | B09-00 to B09-02 |
| `FILE:Course/Lab-Solutions/10b-Lab-Parsing-Addresses-Solutions.sql` | B10 | B10-00, B10-01 |
| `FILE:Course/Lab-Solutions/11b-Lab-Parsing-Phone-Numbers-Solutions.sql` | B11 | B11-00 to B11-02 |
| `FILE:Course/Lab-Solutions/12b-Lab-COLLATE-Solutions.sql` | B12 | B12-00 to B12-07 |
| `FILE:Course/Lab-Solutions/13a-Lab-Data-Quality.sql` | B13 | B13-00 (the reference query; the lab has no one right answer) |
| `FILE:Course/Lab-Solutions/14b-Lab-Orthogonal-Data-Solutions.sql` | B14 | B14-00 to B14-03 |
| `FILE:Course/Lab-Solutions/15b-Lab-Scoring-Solutions.sql` | B15 | B15-00 to B15-04 |

The `ZIP:` bundle members and `Course/Lab-Files-For-Students.zip` are owned by step 23-book. They are not in this section.

Each student prompt has a `CHECK` line (a row count, the expected columns, or a property of the result). Each solution has an
exact result in a case. The student files do not show the answers. `check_files.py` looks for solution text in the student files.

Examples that the lessons repeat (the `NormalizeCustomer` and `EnhanceCustomer` CTEs of files 09, 13 and 15, and the
view `course.EnhancedCustomer` of the setup script) have one text in each file, as the original lessons had. The ETL text of
file 13 is the text of the view. The text of file 15 uses the view for the customers and repeats the CTEs for the marketing list.

Lab 13 (`Course/Lab-Solutions/13a-Lab-Data-Quality.sql`) has no student file and no solution by design: its text says
"There is no right answer". The file name stays (see `defects.md`).

`defects.md` has the defects and the dialect differences found while porting.
