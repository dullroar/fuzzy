# Study guide 12: Tying It All Together

*Core question:* Does the whole pipeline find the right pairs, and can you explain each one?

Chapter: [Tying It All Together](../12-Tying-It-All-Together.ipynb) · Answers: [answers/12.md](answers/12.md)

## What this guide is for

When you finish this guide, you can do these things:

- Explain why a strict join on eight columns finds nothing, and why an `OR` join finds almost everything.
- Trace one import row against one customer through each normalizing step to a score and a decision.
- Predict which import rows the filter step loses, and say why `NULL` loses them without a sound.
- Tell a pair count from an import-row count, and say why the two differ.
- Write the query that proves a claim about one pair of rows, by `id`.

Out of scope: how each single technique works. Names, addresses, phones and the rest have their own chapters and guides. Here we only ask if the parts, in a row, give an answer that you can defend.

## Before you begin

Start the container and restore the practice copy of the data. The steps are on the page [docker/README.md](../docker/README.md), and I will not repeat them here. Do that first and come back.

Write your prediction down before you run anything. A guess you make after you see the answer is not a guess. Keep your log in a file outside the repository.

The words of this chapter:

- **Pipeline.** A short list of steps that run in order: filter, normalize, join, score, decide. Each step can be run again with the same result.
- **Scoring column.** One of the eight columns that count toward a match. The chapter drops the other five.
- **Score.** The number of scoring columns that agree for one customer and one import row. The top score is 8.
- **Tie.** Two customers with the same top score for one import row. The data can not choose between them.
- **Verdict.** The decision for one import row: a match, a tie, a weak match to review, or filtered out.

## The matching problem

Marketing sent a list of 34 prospects, and you must say which of them are already customers. The chapter's question is "how many existing customers are in the import, and how many are new?" The dirt is every kind of dirt at once: punctuation, a ZIP+4, `Road` for `Rd`, missing companies, missing emails, two impossible rows and a duplicate.

Take the customer with `id` 428 and the import row with `incoming_id` 8. Both are Mortimer Snedley, Mortimer Snedley Estate, 443 Arroyo, Raton. Any person sees one entity. The database says no: the address reads `443 Arroyo Rd` on one side and `443 Arroyo Road` on the other, and the ZIP is `87740` against `87740-0956`. (The Snedleys again. They never leave.)

## The rule to identify

The main technique of this chapter is the pipeline itself: filter the impossible rows, normalize both sides, join, then score. Answer the five questions for it.

1. **What is compared?** Eight scoring columns: first name, last name, company, address, ZIP, both phones and email. A phone may match in either phone column.
2. **What is normalized first?** Punctuation and spaces are removed, the first name is cut to its initial, the address to 10 characters, and the ZIP to 5.
3. **What counts as equal?** For an exact match, all eight agree after the cleaning. For a score, each column that agrees adds one point.
4. **What information is thrown away?** The rest of the first name, everything after the tenth character of the address, the ZIP+4, and five columns that are never compared.
5. **Which mistake does the rule risk?** Both. The short cuts can join two people who share an initial and a street. A `NULL` that is not handled can lose a true pair, or a whole row.

Write your own answers in your log before you open the answer file.

## Trace one pair

The pair is customer `id` 428 and import `incoming_id` 8. Do the table by hand first. Cover the last two columns, fill them in on paper, and then uncover them. Each value has a case that proves it.

| Step | Column | Before (customer, import) | Function | After | Case |
| --- | --- | --- | --- | --- | --- |
| 1 | address | `443 Arroyo Rd`, `443 Arroyo Road` | `=` | not equal | SG12-TRACE-ADDR-RAW |
| 2 | address | the same two | `LEFT(sg_norm(address), 10)` | `443ArroyoR` on both | SG12-TRACE-ADDR |
| 3 | ZIP | `87740`, `87740-0956` | `LEFT(zip, 5)` | `87740` on both | SG12-TRACE-ZIP |
| 4 | company | `Mortimer Snedley Estate` on both | `sg_norm(company)` | `MortimerSnedleyEstate` on both | SG12-TRACE-COMPANY |
| 5 | names | `Snedley` and `Mortimer` on both | `sg_norm(last)` and `LEFT(first, 1)` | `Snedley` and `M` on both | SG12-TRACE-NAME |
| 6 | phone | `575-555-0956` | `sg_phone(phone1)` | `5755550956` on both | SG12-TRACE-PHONE |
| 7 | email | `mortimer.snedley@example.com` on both | `=` | equal, no change needed | SG12-TRACE-EMAIL |
| 8 | all eight | the normalized pair | one point for each equal column | score 8 | SG12-TRACE-SCORE |
| 9 | decision | the scores of import 8 | best score, and how many tie for it | best 8, tied 1, 3 candidates, so a match | SG12-TRACE-DECISION |

`sg_norm` and `sg_phone` are two small macros in the case setup. `sg_norm` is the chapter's `REPLACE(TRANSLATE(...), ' ', '')`, and `sg_phone` is the same idea for phone punctuation. Step 1 is the failure that started the chapter. Steps 2 and 3 are the repair. Step 9 is the rule: a match needs a high score and no tie.

(Look at step 7. Why did email need no cleaning, and what would happen if one side had a capital letter?)

## Compare the designs

There are five ways to join the 508 customers to the 34 import rows, and they run from too strict to too loose. The last one is a scored join on the cleaned data. Each count comes from the case in the last column.

| Design | Result | Case |
| --- | --- | --- |
| Strict `=` on the eight raw columns | 0 pairs | SG12-COUNT-STRICT |
| `OR` on the eight raw columns | 13131 pairs, of 17272 possible | SG12-COUNT-OR |
| Light cleaning, then `AND` | 1 pair | SG12-COUNT-LIGHT |
| Full cleaning and `COALESCE`, then `AND` | 19 pairs, 19 import rows, of 27 scored | SG12-COUNT-NORM |
| Full cleaning, then a score | 15 clear matches, 1 tie, 11 weak, 7 filtered out | SG12-COUNT-SCORE |

Now the questions of the template, in words:

- **Matches found.** Strict finds none and light cleaning finds one. Full cleaning finds 19 import rows, and the score gives a verdict to all 27 that reach it.
- **False matches.** The `OR` join is the bad one: it calls nearly every pair a match, because an empty company equals an empty company. The exact join on clean data has few. The score can show a tie, which is a false match waiting for a person to pick.
- **Missed matches.** Strict misses everything. The exact join misses a pair if one column is a little off, and the score does not (it shows a weak match to review).
- **Cost to run.** Every design is one join, and the `OR` join is the dearest, since the database can not use the equality to narrow the work. Here the data is small and that does not show.
- **Easy to explain.** Strict and exact are easy: "all eight agree." The score needs one more sentence: "eight points, and the top must be alone."

Notice that 19 pairs is not the same as 19 customers. One customer can be found by two import rows, and the failure modes show it.

## Exercises

Run the cases in the container shell with `python3 exercises/run.py --guide 12`. With `--show` it prints each query and its rows. `ok` means the result agrees. The file for the edit is in `study-guides/cases/12/`.

### Exercise 1: Cut the address longer

Build on chapter case NB12-C024. The light-cleaning join cuts the address to 10 characters, and `Arroyo Rd` and `Arroyo Road` differ at the 13th. Before you run it, **predict** the count if you **change** `LEFT(C.address, 10)` to `LEFT(C.address, 13)` on both sides. Then **check** the count. (Is a longer cut safer, or just stricter?) Case: SG12-EX1-LEFT13.

### Exercise 2: Edit a CSV and watch the score move

Open `study-guides/cases/12/incoming_edit.csv`. It holds import rows 7 and 8, and the ZIP of row 8 now reads `87741-0956`. Before you run them, **predict** how many exact pairs the two original rows find, how many the edited file finds, and the score of row 8 against customer 428 in the edited file. Then **check** all three. Now make your own edit: put the ZIP back and change the last digit of a phone number instead. Does the score fall by the same amount? Cases: SG12-EX2-ORIG, SG12-EX2-EDIT and SG12-EX2-SCORE, built on NB12-C067.

### Exercise 3: Keep the ZIP+4

Build on chapter case NB12-C067-imports. The pipeline cuts the ZIP to five characters. **Change** the join so that it compares the full ZIP of both sides, and **predict** how many pairs survive. **Check** the count, and then say which part of the data decides the answer. Case: SG12-EX3-ZIP.

### Exercise 4: Take out the COALESCE

Build on chapter case NB12-C059. **Predict** the number of pairs when the join compares with a plain `=` on every column, and the number when only `Company` gets a `COALESCE`. **Check** both in one row. Why does one column carry all the difference? Case: SG12-EX4-NULLS.

### Exercise 5: Repair the filter

Build on chapter case NB12-C042. The filter loses five rows because `NULL` makes a test neither true nor false. **Change** the tests to use `COALESCE` so a missing state or a missing email counts as impossible, and **predict** the counts of impossible and possible rows. **Check** them, and then decide where the five rows should go. Case: SG12-EX5-FIXED.

## Failure modes and boundaries

Each claim has a label and a case with the evidence.

1. **SQL rule.** `NULL = NULL`, `NULL IN (...)` and `NULL NOT IN (...)` are all `NULL`, not true and not false. Evidence: SG12-FM-NULL. A join on a `NULL` never matches, and a `WHERE` drops it.
2. **SQL rule.** A row with a `NULL` state or email can land in neither the possible nor the impossible table. Evidence: SG12-FM-LOST names the rows that the two filters both skip. The chapter keeps this bug on purpose.
3. **DuckDB rule.** `strpos` returns 0 when the text is not found, and `NULL` when its input is `NULL`. Evidence: SG12-FM-STRPOS. Check your own database, since `CHARINDEX` in SQL Server does the same for the first and not always for the second.
4. **This data.** Import row 7 ties two customers at the top score. Evidence: SG12-FM-TIE. The rows we have can not choose, and a person must.
5. **This data.** One customer can be found by two import rows, so pairs and import rows differ. Evidence: SG12-FM-DUP lists the import rows that find customer 329. The import file has a duplicate.
6. **This data.** An import row removed by the filter has no candidate at all, so it is a new prospect by decision and not by score. Evidence: SG12-FM-FILTER, for import row 34 (a Canadian address).

## Dialect notes

The SQL Server original used `SELECT ... INTO`, `TOP`, `CHARINDEX`, `IIF` and `ISNULL`. DuckDB has `CREATE OR REPLACE TABLE ... AS SELECT`, `LIMIT`, `strpos`, `CASE WHEN` and `COALESCE`, and the `CREATE OR REPLACE` makes each step safe to run again. `TRANSLATE`, `REPLACE` and `LEFT` are the same. In another database, look at how it treats a `NULL` in `NOT IN` before you trust a filter, and check what its `strpos` or `CHARINDEX` gives for a `NULL`.

## Connections

The pipeline uses what every earlier chapter taught: clean first (chapters 3 to 8), then compare. The score is the method of [The Big Score](../10-The-Big-Score.ipynb), and the habit of counting the dirt before you match comes from [Data Quality, or GIGO](../11-Data-Quality-Or-GIGO.ipynb). The next chapter, [Code Is Data Too](../13-Code-Is-Data-Too.ipynb), takes up the one case study that is left.

## Self-check

1. Trace customer `id` 428 and import `incoming_id` 8 through the address and the ZIP. What are the four values after the cleaning?
2. Explain why a filter written as `state IN (...)` and one written as `state NOT IN (...)` can both skip the same row.
3. A new import row has the right name and phone, and no email and no ZIP. Can it still reach a high score, and would the exact join find it?
4. Which query would prove that two import rows find the same customer? Write it, then compare it with the cases.
