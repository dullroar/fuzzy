# Defects found in chapter 06 (Phone Numbers)

One row for each confirmed defect. A passing case is a regression case: it fails if the defect returns.

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| NB06-C002 | cells 2, 5 and 11 (dialect difference) | `TRANSLATE` in SQL Server follows the case-insensitive collation, so `Ext.` loses `x` and `t`. DuckDB `translate()` is case sensitive and leaves `xt` in `8005551234xt67`. | The extension letters go, as the lesson shows. | `NB06-C002` and `NB06-C005` use `upper()` first. `NB06-C002-case` shows the difference. |
| NB06-C002 | cell 2, list of formats | `LEFT(..., 10)` of `1-800-555-1234`, `+1 (800) 555-1234` and `18005551234` gives `1800555123`, a wrong 10-digit number. The text says only that the country code gets in the way. | The reader sees which formats the `LEFT` shortcut breaks. | `NB06-C002-formats` lists all formats with the digits and the `LEFT 10` result. |
| NB06-C002 | cell 2, `Aunt Judy's #` | The apostrophe is not in the list of characters to remove. The digits keep it (`5555551234'`). `LEFT` 10 hides it. | The reader sees that the full normalized value is not clean. | `NB06-C002-formats` shows the apostrophe in the `Digits` column. |
| NB06-C002 | cell 1, prose on leading zeros (not in the original queries) | A number such as `020 7946 0958` as `BIGINT` gives `2079460958`: the leading zero is lost and the length falls from 11 to 10. | A raw identifier stays text. | `NB06-C002-zero` |
| NB06-C008 | cell 8 | A 10-digit number that starts with `1` (for example `1235551234`) passes the `LEFT(..., 1) = '1' AND LEN > 9` test. `SUBSTRING(..., 2, 10)` then gives 9 digits, `235551234`. | The reader sees that the country-code test is a heuristic. | `NB06-C008-ten` |
| NB06-C011 | cell 11 | `442555123467` is a San Diego number with an extension, or a country code 44 number. The text cannot tell. | Both readings show. | `NB06-C011-readings` |
| NB06-C017 | cell 17 | The query counts distinct (last name, first name, home phone). Customers with the same names and home phone merge into one row (the `Snedley` records). The query also reports `HomePhone` for the mobile matches. It counts 26 customers. The distinct customer ids are 28. | The count names what it counts. | `NB06-C017` (26 rows of names) and `NB06-C017-ids` (28 ids). `NB06-C017-shared` shows incoming record 6 with six master records. |
| NB06-C014 | cell 14 (dialect difference, not a book bug) | `DECLARE`, `TRANSLATE` of 8 characters to 8 characters and `[bracket id]` are SQL Server forms. | The same four counts. | `NB06-C014` uses `translate()` and double-quoted aliases. It gives 24, 67, 40 and 32. |
| NB06-C014 (prose) | cell 20, last seven digits when an area code is missing | A match on the last seven digits fits records with different area codes (11 endings in the master). | The reader sees the false-match risk. | `NB06-C014-suffix` |
| NB06-C022 | cell 22 | `RIGHT(x, 4)` matches `123-45-5555` as well as `555-55-5555`. The warning in the text says 10,000 possibilities, and the query hides it. | The reader sees both matches. | `NB06-C022-false` |
| NB06-C024-B1 | cell 24 | The `sql` block selects from `Customer`, which has no tax id column in this book. | The block runs on a stand-in table. | `NB06-C024-B1` |
