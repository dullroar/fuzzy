# Defects found in chapter 05 (Email)

One row for each confirmed defect. A passing case is a regression case: it fails if the defect returns.

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| NB05-C002 | cells 2 and 8 | `replace(email, '.', '')` removes every period, also in the domain. `dana@example.test` and `dana@exampletest` become equal. In the checked-in data, the invalid incoming address `dkines@examplecom` matches a customer this way: the first query counts 39, and 38 once the invalid address is excluded. | The reader sees that the rule equates different domains, and that periods are removed only from the part before the `@` when the domain matters. | `NB05-C002-domain` shows both rules. `NB05-C002` (39) and `NB05-C008` (38) record the counts. |
| NB05-C011 | cell 11 (design limit, not a code error) | The normalization rule has no case folding. `Pat.Lee@Example.test` is not equal to `pat.lee@example.test`. The same rule makes `pat.lee.example.test` (no `@`) equal to the stored address, because it removes the `@`. | The validity test runs before the normalization, as the text says, and the case difference is visible. | `NB05-C011-variants` and `NB05-C011-trim` record each variation. |
| NB05-C014 | cell 14 (dialect difference) | `DECLARE @name` has no DuckDB twin. A missing value in an `IN` list gives `NULL`, not `false`. | The same answer for the sample values, and a visible `NULL` rule. | `NB05-C014` uses a `WITH` clause. `NB05-C014-null` records the `NULL` behavior. |
| NB05-C005 | cells 5 and 8 | `0 IN (CHARINDEX(...), CHARINDEX(...))` is `NULL` for a missing address, so the address is not reported as invalid. | The reader sees that a `NULL` address passes the test unflagged. | `NB05-C005-missing` shows each variation. |
