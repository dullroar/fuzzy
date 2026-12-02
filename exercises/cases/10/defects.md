# Defects found in chapter 10 (The Big Score)

One row for each confirmed defect or dialect difference. A passing case is a regression case: it fails if the defect returns.

## Scoring model (for the reader)

- Each of five attributes gives a weight when it matches: `LastName`, `FirstName` (first letter), `Address1` (first 10 characters), `PostalCode` (first 5 characters) and `MobilePhone` (dashes removed). The original weight is 1 for each attribute, so the top score is 5.
- The score of a customer is the sum of the weights of the attributes that match. The cut-off is a business choice. The data shows a gap: 20 customers score 5, 4 score 4, 1 scores 3, and the rest score 2 or less. The cut-off is somewhere above 2.
- Section "Tuning Scores" gives `MobilePhone` a weight of 5. The top score is then 9, and the near misses that match on phone score 8.

## Defects

| Inventory ID | Original location | Failing input | Expected behavior | Passing case |
| --- | --- | --- | --- | --- |
| NB10-C018 | cell 18 (dialect difference and latent bug) | The view used `SELECT TOP 10` with no `ORDER BY`. The ten rows are any ten rows, in SQL Server and in DuckDB (with `LIMIT 10`). | The view names its order: highest score first, then names. The ten rows are the same on each run. | `NB10-C018` and `NB10-C020`. |
| NB10-C033 | cell 33 (dialect difference) | `TOP 100 PERCENT ... ORDER BY` in a view does not give a sorted result to the query that uses the view. | Each query that shows a ranking has its own `ORDER BY`, with a tie-breaker. | `NB10-C035`, `NB10-C047` (ordered by score, then name). |
| NB10-C002, NB10-C035 | cells 2 and 35 (dialect difference) | SQL Server puts `NULL` first in an ascending sort. DuckDB puts it last. The three company rows with no name come first in the original. | The query says `NULLS FIRST`, so the lists keep the original order. | `NB10-C002`, `NB10-C035`. |
| NB10-C020 | cell 20 (dialect difference) | `STRING_AGG` has no order unless it says one. | `STRING_AGG(..., ',' ORDER BY ...)`. | `NB10-C020`. |
| NB10-C040 | cell 40 (dialect difference) | `HASHBYTES('MD5', ...)` cast to `BIGINT` does not exist in DuckDB. | `md5_number_lower(...) >> 1` cast to `BIGINT` is the same key for the same set of reasons. | `NB10-C040`. |
| NB10-C014 | cell 14, naive scoring | The text does not say what a customer with no name or phone scores. Three company rows score 0, because `NULL = NULL` is not true in the equality join. A table that matches itself does not give 5 for each row. | The reader sees 503 customers with a score of 5 and 3 with a score of 0. | `NB10-C014-exact`. |
| NB10-C055 | cell 55 and text "12 seems high" | The text says "we will be digging into why later" and never does. A score of 12 is 3 customer rows (same name, address and phone, different `Company`) times 4 import rows with that phone. | The reader sees the cause and the product. | `NB10-C055-twelve` and `NB10-C055-dups`. |
| NB10-C047 | cell 47 and text | The text says a higher weight "shifts everything upwards" but gives no ranking. It also says "a couple of 2s" where the data has four rows with a score of 2 (three are company rows that match only on address and ZIP code). | The reader changes one weight and sees how the rank of each near miss changes (a tie of three at weight 1, a lead of two at weight 5 or 10). | `NB10-C047-w1`, `NB10-C047-w5`, `NB10-C047-w10`, `NB10-C035-ties`, `NB10-C035-nearmiss`. |
| NB10-C090 | cell 90 (dialect difference, silent wrong result) | `LEFT(RIGHT('00000' + CAST(zip AS VARCHAR(5)), 5), 5)`: SQL Server cut `87740-0956` to `87740` in the `CAST`. A direct copy in DuckDB has no cut: it keeps the last five characters, `-0956`. | `LPAD(LEFT(zip, 5), 5, '0')` gives `87740`. No ZIP has a dash. | `NB10-C090-zipbug` (shows both) and `NB10-C090-zip` (30 ZIP codes of five characters, none with a dash). |
| NB10-C085, NB10-C095 | cells 85 and 95 | `SELECT DISTINCT` over raw columns does not remove the two Snedley, Jr. rows that differ only in the address (`443 Arroyo` and `443 Arroyo Road`). After normalizing, the 33 rows still hold two rows that look alike, because the e-mail address is not in the column list. This is an intended demonstration, not a bug. | The reader sees four rows, then four rows with the e-mail address, then three rows with `DISTINCT`. | `NB10-C085`, `NB10-C095`, `NB10-C098`, `NB10-C101`. |
| NB10-C075, NB10-C089, NB10-C091 | cells 75, 89 and 91 | `--COMMIT;` cells do nothing. | Dropped. DuckDB commits each statement. | None. |
| NB10-C000, NB10-C039 | cells 0 and 39 | A SQL Server connection and a pandas display setting. | Dropped. The runner and the `case()` call replace them. | None. |
