# Chapter 00 defects

No bug in the original notebook was confirmed in this chapter. The differences below are dialect
changes, not bugs. Each has a passing case in `cases.json`.

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| NB00-C008-B1 | cell 8 block 1 | `SELECT TOP 10 * FROM crm.NormalizedCustomer` | DuckDB gives a syntax error. Use `LIMIT 10`. | `NB00-C008-B1` (error), `NB00-C008-B2` |
| NB00-C010 | cell 10 | `CAST('April 1, 1990' AS DATE)` | DuckDB gives a date format error. Parse with `strptime` and a format. | `NB00-C010-ERR`, `NB00-C010` |
| NB00-C005-B1 | cell 5 block 1 | `SELECT * FROM sys.databases` | DuckDB has no `sys` schema. Use `duckdb_databases()`. | `NB00-C005-B1-ERR`, `NB00-C005-B1` |
