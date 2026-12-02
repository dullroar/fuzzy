# Defects found in chapter 03 (Names, Names, Names)

One row for each confirmed defect. A passing case is a regression case: it fails if the defect returns.

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| NB03-C011 | cell 11, the `Suffix` column | `RIGHT(LastName, PATINDEX('%, %', LastName) - 5)` is right only when the name before the comma has seven letters (`Snedley`). For `Smith, Jr.` it gives `.`. For `Woodsworth-Biggleson, III` it gives a long wrong string. | The suffix is the text after the comma and space, for any length of last name. | `NB03-C011-other-lengths` uses `LENGTH(LastName) - INSTR(LastName, ', ') - 1`. `NB03-C011` runs the same formula on the data. |
| NB03-C045 | cell 45, the `Contact Type` test | `RIGHT(@NormalizedName, 3) IN ('LLC', 'INC')` depends on a case-insensitive SQL Server collation. In DuckDB, `Acme Inc` and `Acme Corp.` give `Person`. | A business suffix matches in any letter case. | `NB03-C045-mixed-case` and `NB03-C045` compare `RIGHT(UPPER(...), n)`. |
| NB03-C020, NB03-C023, NB03-C026 | cells 20, 23, 26 (dialect difference, not a book bug) | DuckDB has no `SOUNDEX`. | The lesson shows the same codes: `S530` for `Smith` and `Smythe`, `S534` for both `Snedley` forms, `G620` for all three `Garcia` forms. | The cases call the macro `soundex`, defined in the setup of `cases.json`. `NB03-C026-reference` checks it against standard codes. The macro reads only the leading letters, like the original output. |
| NB03-C031 | cell 31 | `ORDER BY LastName` has ties for the last names that appear more than once, so the row order of the ties is not defined. | A defined order. | `NB03-C031` sorts by `LastName, FirstName`. |
| NB03-C009-B1, NB03-C043-B1 | cells 9 and 43 (static text) | The four spellings of `Snedley, Jr.` and the four full names were text only. | The reader can run and change them. | `NB03-C009-B1` and `NB03-C043-B1`. |
