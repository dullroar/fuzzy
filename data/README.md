# Teaching data

These CSV files are the source of data for the book's exercises. Open them in a text editor, change a
field, and reload them in DuckDB to see which match or score changes.

All data is synthetic. Names, phone numbers (555 exchange), e-mail addresses (`example.com`,
`.test`) and street addresses are invented. Do not add data from real people.

## File format

| Rule | Detail |
| --- | --- |
| Encoding | UTF-8, no byte order mark |
| Line end | LF |
| Header | The first line holds the column names |
| Separator | Comma. A field with a comma, a quote or a line end is in double quotes. A double quote inside it is doubled. |
| NULL | An empty field with no quotes (`,,`) is NULL. |
| Empty string | A field of two double quotes (`""`) is the empty string. No file uses it now. |
| Leading zeros | ZIP codes and phone numbers are text. Read them as text (`all_varchar = true`), or `07009` becomes `7009`. |
| Unicode | The loader must read UTF-8. The source data has only ASCII characters today; add other characters when a lesson needs them. |

The exception is `import_customers.csv`. It keeps the original import file as it was shipped. Its
NULL is the four letters `NULL`, so read it with `nullstr = 'NULL'`.

## Files

| File | Rows | Legacy name | Content |
| --- | --- | --- | --- |
| `customers.csv` | 508 | `crm.Customer` | The customer master (the "left" side) |
| `incoming_customers.csv` | 34 | `dbo.PotentialMatches` | The incoming list (the "right" side) |
| `postal_abbreviations.csv` | 51 | `ref.PostalAbbreviations` | State names, FIPS codes and postal codes |
| `import_customers.csv` | 34 | `Setup/ImportCustomerDataDemoFile.csv` | Five-column export of the incoming list |
| `course_customers.csv` | 10 | `Customer` in `Course/00-Setup-Scripts.sql` | Course lab customers |
| `course_marketing_list.csv` | 9 | `MarketingList` in the same script | Course lab marketing list |

### customers.csv

Columns: `id`, `first_name`, `last_name`, `company_name`, `address`, `city`, `county`, `state`, `zip`,
`country`, `phone1`, `phone2`, `email`, `web_address`.

- `id` is the key: 1 to 508, unique. It replaces the SQL Server identity column. The legacy script
  numbers rows in `ORDER BY last_name, first_name` order. Ties (same names) keep the order of the seed
  file, and the sort ignores case. NULL names (the three companies) come first.
- `zip` is five digits. The seed stored ZIP as a number; the legacy script padded it with zeros.
  The padding is now in the file.
- `country` cycles through `USA`, `U.S.A.`, `US`, `U.S.`, `United States` by row number. The legacy
  script computed it. It is in the file, so you can edit one value to test a change.
- Dirty values are on purpose: duplicate people (the `Snedley` family), one `Snedley, Jr.` with a comma
  in the last name, three company-only records, and a mix of spellings of the country.
- The `NormalizedCustomer` view is not a file. It comes from this table: the SQL renames the columns and
  removes `-`, `(`, `)` and spaces from the phone numbers.

### incoming_customers.csv

Same columns as the master, with `incoming_id` (1 to 34, unique) in place of `id`. The key links
nothing: incoming records have no master key, because finding the match is the task.

The legacy script took master rows, then made them dirty: renamed first names (`Gerald`, `Roz`, `G.`),
cut area codes, set some ZIP codes and one state to NULL, wrote `L.A.` and `St. Martins` as cities,
changed `Rd` to `Road`, and added `-NNNN` to the ZIP code. Do not repair these values. The lessons
match them.

Records to use as evidence:

| incoming_id | Why |
| --- | --- |
| 5 and 31 | Exact duplicates (`O'Connor`, Kaitlyn). The master has one `O'Connor` record. |
| 10, 32 and 33 | Ambiguous: three `Mortimer Snedley, Jr.` records that differ in address spelling, company and e-mail. They are close to the master Snedley records at one address. |
| 34 | Unmatched: `Clive Snedley`, Renous, NB. No master record has his name, address or Canadian postal code. |
| 12, 19 | Leading zeros in the ZIP code (`07009-3423`, `01602-8576`). |
| 19 | Dirty e-mail (`dkines@examplecom`). |

The legacy script states that the exact eight-column join finds zero absolute matches. The test checks
this.

### import_customers.csv

The incoming list as the import wizard shows it: `LastName`, `FirstName`, `Address1`, `PostalCode`,
`MobilePhone`. It is `incoming_customers.csv` with columns `last_name`, `first_name`, `address`, `zip`
and `phone1`, row for row. The test checks this.

### postal_abbreviations.csv

Columns: `StateOrProvince`, `FIPS`, `Abbreviation`. Fifty states and the District of Columbia.
`Abbreviation` is the key. The course list has the same rows.

### course_customers.csv and course_marketing_list.csv

Small lab tables. The comments in `Course/00-Setup-Scripts.sql` explain each test case: reversed names,
a missing ZIP, `Jon` and `John`, a phone with text, `Street` and `Ln`, and `O'Fallon` and `OFallon`.
`TotalPurchases` and `TotalSpent` are NULL for one customer. `ZIP` in the marketing list was a number in
one row (`87740`); it is text here.

## Provenance

- `customers.csv` comes from `Setup/Insert_USFakeDemoData.sql` and the `INSERT ... SELECT` in
  `Setup/Recreate_Environment.sql`.
- `incoming_customers.csv` comes from `Setup/Populate_PotentialMatches.sql`.
- `postal_abbreviations.csv` comes from `Setup/Recreate_Environment.sql`.
- `import_customers.csv` is `Setup/ImportCustomerDataDemoFile.csv`, unchanged.
- The course files come from `Course/00-Setup-Scripts.sql`.

The legacy scripts stay in the repository as the record of the source.

## Check and rebuild

```sh
python3 exercises/test_data.py           # compare the CSVs with the legacy scripts
python3 exercises/test_data.py --write   # rebuild the CSVs from the legacy scripts
```

`--write` overwrites your edits. Copy a file before you edit it if you want to keep both versions.
After you edit a CSV, the check fails on purpose: it proves the files still equal the legacy data.
