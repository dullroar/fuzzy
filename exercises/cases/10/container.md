# Container check for chapter 10 (The Big Score)

No host dependence found. 2026-12-01

Checked: each code cell and each case in `cases.json`. No case uses an absolute path, a home directory, the date or time, a time zone, a locale, a network address or a file outside `data/`. No case expects an error. All 57 cases and the notebook pass in the container. The cases also pass on a copy of the six CSV files with the rows in reverse order, so no tie in an `ORDER BY` changes a result.

## Ties in ORDER BY (voice pass, 2026-12-01)

I looked at each case of this chapter that has an `ORDER BY` and found no case that needs a tie-breaker or an `unordered` mark. The cases that list customers sort on last name, first name and then address (`NB10-C002`, `NB10-C035`, `NB10-C040`, `NB10-C047`, `NB10-C055`), on a count and then a name (`NB10-C014`, `NB10-C081`), or on the Snedley rows with a column that tells the rows apart (`NB10-C060`, `NB10-C063`, `NB10-C066`, `NB10-C069`, `NB10-C085`, `NB10-C098`, `NB10-C101`). In the expected rows no two rows share a sort key, with one exception: `NB10-C095` has two Snedley, Jr. rows that are the same in every column, and rows that are equal in every column can swap without changing the result. The three rows of `NB10-C002` that have no name differ in `Address1`, which is the third sort key. The ranking cases `NB10-C047-w1`, `NB10-C047-w5` and `NB10-C047-w10` sort on `Rank` and then last name, and the five last names differ. I also ran all cases against six copies of the CSV files with the data rows in a random order (seeds 1 to 6): all passed each time. I did not run the `C035`, `C040` and `C047` queries without `LIMIT`, so a tie exactly at the cut after row 10 or row 35 is ruled out only by the six shuffles.
