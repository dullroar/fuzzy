# Defects found in chapter 14 (The Data "Model")

One row for each confirmed defect or dialect difference. A passing case is a regression case: it fails if the defect returns.

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| NB14-C002, NB14-C005, NB14-C008, NB14-C011, NB14-C014 | cells 2, 5, 8, 11 and 14 (dialect difference) | `SELECT TOP 10 *` with no `ORDER BY` gives no fixed rows. `TOP` does not exist in DuckDB. | `LIMIT 10` with an `ORDER BY` on a stable column gives the same rows for each reader. | The five cases with the same IDs (columns and 10 rows). |
| NB14-C002 to NB14-C014 | whole notebook | The text describes the objects, but nothing checked that they and their columns exist. | The live database lists each object, its type and its columns. | `NB14-C002-objects`, the five `NB14-*-columns` cases and `NB14-counts`. |
| NB14-C006 | cell 6 | The text does not show what the view changes in the data. | The view renames columns and keeps only digits in phone numbers. | `NB14-C006-phone`. |
| NB14-C012 | cell 12 | The first ten rows hide the states with no customers. | The view has `Total = 0` for AL, DE, VT and WV. | `NB14-C012-zero`, `NB14-C012-top`. |
