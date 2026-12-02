# Defects found in chapter 12 (Tying It All Together)

One row for each confirmed defect or dialect difference. A passing case is a regression case: it fails if the defect returns.

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| NB12-C036, NB12-C037 | cells 36 and 37 (book bug, same in SQL Server) | `state NOT IN (...)`, `state IN (...)` and `0 IN (CHARINDEX(...))` give NULL for a row with a NULL state or a NULL email. The row is in neither `ImpossibleData` nor `PossibleData`. Import rows 1, 2, 3, 9 and 11 vanish with no message. | The reader sees 34 imported, 27 possible, 2 impossible and 5 in neither, and the IDs of the five rows. | `NB12-C042-lost` and `NB12-C042-total`. |
| NB12-C067 | cell 69 (text does not match the data) | The text said 67% of the import rows match perfectly. The CSV gives 19 of 27 (70%). | A count of import rows, and the text now says 70%. | `NB12-C067-imports` (19 pairs, 19 import rows, 27 scored). |
| NB12-C070 | cells 70 and 72 (text does not match the data) | The score adds a point for every import row that touches a customer, so one import row raises the score of several customers (score 36). The text says at least 24 of 27 import rows show six attributes or above. A count by customer cannot show that. | Follow each import row by ID: one verdict for each of the 34 rows. | `NB12-V-pairs`, `NB12-V-verdict` and `NB12-V-summary` (15 match, 1 tie, 11 weak, 7 filtered out). |
| NB12-C070 | cells 70 to 72 (lesson, not a book bug) | The book gave no way to follow one import row to its customer. | A known match (import 8 to customer 428, score 8), an ambiguous case (import 7, a tie between customers 427 and 428) and an unmatched row (import 34, filtered out, no candidate). | `NB12-V-known`, `NB12-V-ambiguous` and `NB12-V-unmatched`. |
| NB12-C070 | cells 70 to 72 (lesson, not a book bug) | The book gave no way to test a change in a copy. | A changed email in a copy of the normalized import loses the email point for import 8. The original keeps it. | `NB12-V-edit` and `NB12-V-edit-check`. |
| NB12-C070 | cell 70 (dialect difference) | `IIF` does not exist in DuckDB as used here. | The same 25 rows. | `NB12-C070` uses `CASE WHEN`. |
| NB12-C004, NB12-C008, NB12-C011 | cells 4, 8, 11 (dialect difference) | `TOP 10` and `[bracket name]` do not exist. | `LIMIT 10` and `"quoted name"` give the same rows and columns. | `NB12-C004`, `NB12-C008`, `NB12-C011`. |
| NB12-C033 to NB12-C038, NB12-C045 to NB12-C049, NB12-C053, NB12-C054 | cells 33 to 38, 45 to 49, 53, 54 (dialect difference) | `SELECT ... INTO` and `COMMIT` do not exist. | `CREATE OR REPLACE TABLE ... AS SELECT` makes each step repeatable. | `NB12-C033`, `NB12-C034`, `NB12-C036`, `NB12-C037`, `NB12-C045`, `NB12-C046`, `NB12-C048`, `NB12-C053`. |
| NB12-C036, NB12-C037 | cells 36 and 37 (dialect difference) | `CHARINDEX` does not exist. | `strpos` gives the same positions. | `NB12-C039` (impossible rows 19 and 34). |
| NB12-C064 | cell 64 | `NULL = NULL` | `Not Equal!`: the comparison gives NULL, so `CASE` takes `ELSE`. | `NB12-C064`. |
