# Defects found in chapter 04 (Location, Location, Location)

One row for each confirmed defect. A passing case is a regression case: it fails if the defect returns.

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| NB04-C012 (dialect difference, not a book bug) | cells 8, 10, 12 | `Address1 LIKE '%Road%' OR ... '%South%' OR ... '%State%'` finds 19 addresses in SQL Server, which ignores case. DuckDB `LIKE` respects case and finds 15. `6 S Broadway St`, `8728 S Broad St`, `92 Broadway` and `721 Interstate 45 S` are lost, and the `BRdway` lesson disappears. | The lesson (a naive `REPLACE` damages `Broadway`) still shows. | `NB04-C012` uses `ILIKE` and gives 19 rows. `NB04-C012-CS` records the 15 of `LIKE`. `NB04-C015` and `NB04-C018` use the macro `replace_ci` and give `BRdway` and `BRd`. |
| NB04-C035 | cell 35 | `SELECT TOP 10 ... FROM crm.NormalizedCustomer` has no `ORDER BY`. The first ten rows are not defined. | A defined order. | `NB04-C035` reads `crm.Customer` and sorts by `id`. |
| NB04-C009 | cell 9 | `DECLARE @Street2 ...` does not exist in DuckDB. | The variables become a `WITH` query. The result is the same. | `NB04-C009` |
| NB04-C003, NB04-C006 | cells 3 and 6 | `SELECT TOP 10 ... ORDER BY LEFT(Address1, 10)` is a syntax error in DuckDB. | `LIMIT 10`. | `NB04-C003`, `NB04-C006` |
| NB04-C031 (new demonstration) | cell 31 and the ZIP discussion | `LEFT(zip, 5)` is the advice of the chapter. It loses information in three places and the chapter did not show it. | The reader sees each loss with a check. | `NB04-C025-ZERO` (`07009` as a number is 7009), `NB04-C031-LOSS` (`87740-0956` and `87740-0957` become one value), `NB04-C031-CA` (`E9E 0B6-6438` becomes `E9E 0`). |
| NB04-C001-B1 | cell 23 (State) | The text says to map state names with a reference table, but gives no example. | The reader runs the reference lookup. | `NB04-C023-NAME`, `NB04-C023-STATE` (the codes `NB` and NULL have no match). |
