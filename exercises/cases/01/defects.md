# Defects found in chapter 01

Each row is a defect that was reproduced in DuckDB on the teaching data. The passing case shows the correct behavior.

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| NB01-C002 | cell 2 (`SELECT *` from the state counts, first ten rows) | `SELECT * FROM crm.CustomerCountByState LIMIT 10` has no `ORDER BY`. Two runs gave a different first row (`CA` on one run, `VT` on another). | A first row that cannot repeat is not a result. Add `ORDER BY Total DESC, State`, and the first row is `CA` with 72. | `NB01-C002` (ten rows, columns only) and `NB01-C002-ORD` (exact rows) |
| NB01-C005 | cell 5 (`TOP 10 ... ORDER BY State`) | `ORDER BY State` alone ties. Nine customers are in AZ, and the ten-row limit keeps only three of them. | Add `LastName, FirstName, City, Address1` to the `ORDER BY`. The same ten rows return on every run. | `NB01-C005-TIE` (AZ: 3 kept, 9 in table) and `NB01-C005-FIX` (exact rows) |
| NB01-C061 | cell 61 (`WHERE EXISTS` fix for the `NULL` join) | The subquery does not refer to `SC`, so `EXISTS` is true for every row. The query returns all 34 import rows, not only the rows that match. | Correlate the subquery and compare with `IS NOT DISTINCT FROM`. 29 import rows match, and 3 of them have `NULL` names. | `NB01-C061` (34 rows) and `NB01-C061-FIX`, `NB01-C061-NULLS` |
| NB01-C065 | cell 65 (`LEFT OUTER JOIN` with `TOP 10`) | `ORDER BY A.StateOrProvince` alone ties for a state with several import rows (California has three). The order of those rows is not defined. | Add `P.incoming_id` to the `ORDER BY`. | `NB01-C065` (exact rows) |
| NB01-C058 | cell 58 (`SET ANSI_NULLS OFF`) | DuckDB has no `ANSI_NULLS` setting. The statement fails with a syntax error. This is a dialect difference, not a book error: the lesson (the setting does not help) stays true. | The statement fails on purpose. The join then returns the same 32 rows, with no `NULL` names. | `NB01-C058` (error) and `NB01-C058-JOIN` |
