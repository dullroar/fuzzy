# Defects found in chapter 11 (Data Quality, Or GIGO)

One row for each confirmed defect or dialect difference. A passing case is a regression case: it fails if the defect returns.

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| NB11-C014 | cell 14 | The query hid bad grades with an empty text. Nothing counted them, so the size of the problem was not visible. | The reader sees a measure (rows, bad rows, percent) and one clear message for each bad row. | `NB11-C014-measure` and `NB11-C014-tripwire`. |
| NB11-C014 | cells 8 to 14 (lesson, not a book bug) | The book gave no way to test a check against a bad value. | A malformed value added to a disposable copy changes the measure of the copy only. | `NB11-C014-copy`, `-copy-bad` and `-copy-measure` (grade `E`: 2 bad becomes 3). `NB11-C014-customer-*` (ZIP `6O601`: 0 bad becomes 1). |
| NB11-C009 | cell 9 (dialect difference) | Six `INSERT` statements with no separator. DuckDB takes one `INSERT` with six value rows. | The same six rows load. | `NB11-C009` returns a count of 6. |
| NB11-C024, NB11-C031, NB11-C044, NB11-C046, NB11-C048 | cells 24, 31, 44, 46, 48 (dialect difference) | `SELECT ... INTO` does not exist in DuckDB. | The same staging steps run, and repeat without error. | The cases use `CREATE OR REPLACE TABLE ... AS SELECT`. |
| NB11-C026, NB11-C044 | cells 26 and 44 (dialect difference) | `TOP 10` does not exist. In cell 26 the sort `ORDER BY LastName, FirstName` is the same in each run. | `LIMIT 10` gives the same ten rows in each run. | `NB11-C026` and `NB11-C044` (no ties in the first ten last names). |
| NB11-C031 | cell 31 (dialect difference) | `WITH(NOLOCK)` is a SQL Server hint and does not exist. | An empty copy with all columns. | `NB11-C031`. |
| NB11-C034 | cell 34 | The text says the connectivity could not show the column headers of an empty result. DuckDB shows them. | An empty result with 13 named columns. | `NB11-C034` checks 0 rows and the 13 names. |
| NB11-C037 | cell 37 (dialect difference) | `sys.columns`, `sys.tables` and `sys.schemas` do not exist. | The 13 column names, in order. | `NB11-C037` uses `information_schema.columns`. |
| NB11-C053 | cell 53 (dialect difference) | `GETDATE`, `FORMAT` and `SELECT * INTO` do not exist. The output changes each second, so it cannot be compared with fixed text. | A backup statement with a time stamp of 14 digits. | `NB11-C053` checks the shape of the result. `NB11-C053-check` matches the text with a pattern. |
