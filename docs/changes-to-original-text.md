---
gist: "Read when: you want to see which paragraphs of the original book text changed, and why, or you change an exercises/original-text record."
---
# Changes to the original text

This table is for the author. It lists each original paragraph that the plan changed. It comes from `exercises/original-text/*.tsv`, and `python3 exercises/check_voice.py --all` checks the records against the book.

## Counts

| Item | Count |
| --- | --- |
| Original paragraphs (chapters 00 to 14) | 1222 |
| Changed or removed | 26 |
| Of these, removed (class `removed`) | 4 |

The count of original paragraphs is the sum of the `original` figure that `check_voice.py --all` prints for each chapter. That check splits a notebook into paragraphs in its own way, so a figure can differ by one or two from the paragraph counts in `exercises/verification.md`. The other 1196 original paragraphs have no record, so they are unchanged.

Chapters 01, 03, 04, 05, 06, 07, 10, 11, 13 and 14 have no changed original paragraph.

## How to see a change

The original text of the book is kept in `exercises/baseline/` (see its `README.md`). To see the change to one chapter, compare the notebook with its baseline copy, for example `diff exercises/baseline/notebooks/08-Bad-Characters.ipynb 08-Bad-Characters.ipynb`. The baseline copy keeps only the cell types, the cell sources and the attachment names, so read the difference in the `source` lines. `python3 exercises/check_voice.py 08` prints the counts.

## Classes

| Class | Meaning |
| --- | --- |
| `dialect` | The text described SQL Server (T-SQL). It now describes DuckDB. |
| `defect` | The text named a table, a column, a function or a variable that the example does not use. Or it named a real person in an example path. Or it gave a number that the data does not give. |
| `screenshot` | A screenshot of a tool that the reader does not use. A runnable cell replaces it. |
| `removed` | The paragraph is gone and nothing takes its place. |

## Chapter 00 (Preface): 10 changed

| First words of the original | What it is now | Class | Reason |
| --- | --- | --- | --- |
| **Note:** In all following SQL code examples, comments are meant to be | Reworded for DuckDB | dialect | The comment examples used `TOP 10`. They use `LIMIT 10`. (NB00-C008-B1) |
| ```sql /* Comments can be between C-style delimiters and span multiple lines. | Changed for DuckDB | dialect | Same as above. |
| -- The other style of comments simply comment everything -- out until | Changed for DuckDB | dialect | Same as above. |
| :::{warning} One other thing about the examples in this book - "SQL" | Reworded for DuckDB | dialect | SQL Server to DuckDB change in the preface. (NB00-C008-B1) |
| In some other SQL dialects, the same limitation of output rows in | Reworded for DuckDB | dialect | The passage on `TOP` and `DATEPART` describes the DuckDB form. (NB00-C008-B1, NB00-C010) |
| ```sql SELECT * FROM crm.NormalizedCustomer LIMIT 10 ``` | Changed for DuckDB | dialect | Same as above. |
| Similarly, the T-SQL function for extracting parts of a date is understandably | Reworded for DuckDB | dialect | Same as above. |
| Whereas DB2 has these: | Changed for DuckDB | dialect | SQL Server to DuckDB change in the preface. (NB00-C008-B1) |
| ```sql SELECT DATE_PART(DOW, '2023-04-01') [Day of Week (diff name)], DATE_PART(EPOCH, '2023-04-01') [UNIX | Changed for DuckDB | dialect | The passage on `TOP` and `DATEPART` describes the DuckDB form. (NB00-C008-B1, NB00-C010) |
| Rather than have awkward and space-wasting examples of both everywhere I use | Reworded for DuckDB | dialect | Same as above. |

## Chapter 02 (Function Junction): 8 changed

The first `TODO` paragraph stood in two places, so the two `removed` rows cover three paragraphs.

| First words of the original | What it is now | Class | Reason |
| --- | --- | --- | --- |
| ```sql SELECT LEFT(REPLACE(REPLACE(StreetAddress, ' ', ''), '.', ''), 10) AddressPrefix FROM crm.CustomerAddress | Changed to match the teaching data | defect | The block named a table or column that the data does not have. (NB02-C001-B1) |
| 1. Replace all spaces in the results from the first `REPLACE`, also | Same fix | defect | Same as above. (NB02-C001-B1) |
| To illustrate most functions we will use the *crm.CustomerCountByState* view as a | Same fix | defect | Same as above. (NB02-C001-B1) |
| Since in the first example we passed in a valid hexadecimal string | Names `TRY_CONVERT` | defect | The text named `TRY_PARSE` but the example calls `TRY_CONVERT`. (NB02-C047) |
| <mark>**TODO:** Any way to get this error message to wrap? | Removed (two places) | removed | A note from the author to himself about wrapping a long SQL Server error message. The DuckDB messages are short and the PDF wraps them. The author asked for the removal on 2026-12-02. |
| <mark>**TODO:** Any way to get this error message (and the | Removed | removed | Same as above. |
| There's a lot going on in that query. First, we declare and | Names the variable that the code uses | defect | The text named a variable that the code does not use. (NB02-C117) |

## Chapter 08 (Bad Characters): 5 changed

The two figure blocks hold four paragraphs. A runnable cell takes the place of each screenshot. One `TODO` paragraph is removed.

| First words of the original | What it is now | Class | Reason |
| --- | --- | --- | --- |
| :::{figure} ./ImportWizard.png :alt: Typical import wizard | Replaced by a runnable cell | screenshot | The import wizard screenshot became a `DESCRIBE` over `read_csv`. (NB08-C001-F1, NB08-C001-F2) |
| Azure Data Studio import wizard screen ::: | Replaced by a runnable cell | screenshot | Same as above. |
| :::{figure} ./SSMSImportWizard.png :alt: SSMS import wizard | Replaced by a runnable cell | screenshot | Same as above. |
| SSMS import wizard screen ::: | Replaced by a runnable cell | screenshot | Same as above. |
| <mark>**TODO:** Need to get the error above to wrap in | Removed | removed | A note from the author to himself about wrapping a long SQL Server error message. The DuckDB messages are short and the PDF wraps them. The author asked for the removal on 2026-12-02. |

## Chapter 09 (Orthogonal Data): 2 changed

| First words of the original | What it is now | Class | Reason |
| --- | --- | --- | --- |
| ``` Windows example paths (Foo.MyApp files) | The example path uses the name `reader` | defect | The example path named a real person. (NB09-C028-B1) |
| ``` Linux example paths (Foo.MyApp files) | The example path uses `/home/reader` | defect | The example path named a real person. `/home/reader` exists in the container. (NB09-C028-B2) |

## Chapter 12 (Tying It All Together): 1 changed

| First words of the original | What it is now | Class | Reason |
| --- | --- | --- | --- |
| Much better! There are only 27 rows in the *staging.NormalizedImport* table | The text says 70% | defect | The text said 67% perfect matches. The data gives 19 of 27 import rows, which is 70%. The author asked for the change on 2026-12-02. (NB12-C067-imports) |
