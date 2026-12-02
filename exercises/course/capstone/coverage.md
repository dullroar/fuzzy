# Coverage of the capstone course section

Run the section with `python3 exercises/run.py --course capstone`. It runs each case in `cases.json` on one
in-memory database, loaded from the CSV files in `data/`. The setup of the section loads the answer key
`data/capstone/truth.csv` into `course.CapstoneTruth`. The section is not in `exercises/inventory.tsv`
(`"inventoried": false`), because it has no lesson text.
Run `python3 exercises/course/capstone/check_files.py` to check the data files, to run each lab file from empty
state, to prove that each file case is word for word in its file, to look for a solution in the student file,
and to test the reference solution on new input.
`build_cases.py` writes `cases.json`. Read its printed results before you use `--write`. `build_data.py` writes
the two CSV files from the master (`--check` proves that the files agree with it).

A case ID is a tag, a dash, and a number. `A18` is the student file, `B18` the reference solution (the number is
the place of the statement in the file, the first is 00). `CAP` cases are written in `build_cases.py` and compare
the lists with the answer key.

| Cases | What it proves |
| --- | --- |
| `A18-00`, `A18-01` | The list loads into `course.CapstoneIncoming`. |
| `A18-02` | The list has the 41 rows (all columns, in order of `incoming_id`), with the invisible characters. |
| `A18-03` | The exact match on first and last name gives 8 rows. |
| `B18-00` to `B18-09` | The load, the macros and the scoring table of the reference solution run. |
| `B18-10` | The result of the reference solution: `incoming_id`, `customer_id`, `score` of each match at 85 or more. |
| `CAP-00`, `CAP-01` | The answer key has 29 `match`, 8 `none` and 4 `trap` rows. The list has 41 rows, `incoming_id` 1 to 41. |
| `CAP-02` | The naive exact match on name finds 8 of the 29 true matches: fewer than half (`fewer_than_half` is true). |
| `CAP-03` | The reference solution finds 29 of 29 (0 missed), reports no `none` row and no `trap` row, and gives no wrong customer (`meets_target` is true: at least 26 found, no `none` row, at most 1 `trap` row). |

The counts of `CAP-03` are the numbers for the curriculum: found 29, missed 0, false 0 (0 wrong customer, 0 `none` rows,
0 `trap` rows). The look-alike rows score 75 to 83 and the true matches score 93 to 100, so the threshold 85 has room on both sides.

The student file gives the loading SQL, a look at the list, and the exact match that falls short. It does not give the weights
or the answer, and it does not read `truth.csv`. Each exercise has a `CHECK` line.

The `ZIP:` bundle `Course/Lab-Files-For-Students.zip` is not in this section. Step `51-course-bundle` rebuilds it.

`defects.md` has the defects found while making the section.
