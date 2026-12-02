# Study guide 14: Data Model

*Core question:* What in the model makes matching possible, and what makes it hard?

Chapter: [Data Model](../14-Data-Model.ipynb) · Answers: [answers/14.md](answers/14.md)

## What this guide is for

When you finish this guide, you can do these things:

- Name the three tables and two views of the model, and say which one holds the customers, which one holds the import and which one is only a helper.
- Explain why the same fact has a different column name, and sometimes a different shape, in each table.
- Trace one customer and one import row, column by column, and say which columns agree before any cleaning and which agree only after it.
- Predict what a join does when the column on one side is `NULL`.
- Write the query that proves a claim about the model, such as "this view has no key."

Out of scope: how to clean any one field. Names, addresses and phones have their own chapters and guides.

## Before you begin

Start the container and restore the practice copy of the data. The steps are on the page [docker/README.md](../docker/README.md), and I will not repeat them here. Do that first and come back.

Write your prediction down before you run anything. A guess you make after you see the answer is not a guess. Keep your log in a file outside the repository.

The words of this chapter:

- **Customer.** `crm.Customer`, the production table. 508 rows, one for each `id`.
- **Import.** `dbo.PotentialMatches`, the list of 34 prospects. Its key is `incoming_id`, and it is *not* the customer `id`.
- **View.** A saved query that looks like a table. `crm.NormalizedCustomer` and `crm.CustomerCountByState` are views.
- **Key.** A column that names one row and no other.
- **Reference table.** `ref.PostalAbbreviations`, a list of valid states that you check other tables against.

## The matching problem

The chapter looks like housekeeping, and the rest of the book depends on it. Before you compare two rows you must know which columns to compare, what each one is called, and whether anything ties a row back to its source.

The fields here are every field of a customer. The dirt is in the model itself. The customer table says `zip` and the view says `PostalCode`. The customer table says `phone1` and the view says `MobilePhone`. The view keeps digits in the phones and leaves everything else as it found it.

Take the customer with `id` 428 and the import row with `incoming_id` 8. Both are Mortimer Snedley, Mortimer Snedley Estate, at 443 Arroyo in Raton. Any person sees one entity. The model makes you work: the keys do not line up, and the view cleans only some of what you need. (The Snedleys again.)

## The rule to identify

The "technique" of this chapter is the shape of the model: a production table, a view that cleans it, and an import table. Answer the five questions for a match across them.

1. **What is compared?** Columns of the view `crm.NormalizedCustomer` against columns of `dbo.PotentialMatches`. The names do not agree, so you pair them yourself.
2. **What is normalized first?** The view has done two things for you: it renamed the columns and it kept only the digits of the phones. The import table has had nothing done to it.
3. **What counts as equal?** Whatever you decide, column by column. A column that looks the same on the page (`575-555-0956` and `5755550956`) is not equal to the database.
4. **What information is thrown away?** The view has no `id`. Once a row is in the view, nothing says which customer it came from. The punctuation of the phones is gone too.
5. **Which mistake does the rule risk?** Both. A column that was cleaned on one side only gives a missed match. A `NULL` that is treated as a value gives a false match.

Write your own answers in your log before you open the answer file.

## Trace one pair

The pair is customer `id` 428 and import `incoming_id` 8. Do the table by hand first. Cover the last two columns, fill them in on paper, and then uncover them. Each value has a case that proves it. The view row for customer 428 is the one with the company `Mortimer Snedley Estate`, and the cases find it by company and address, since the view has no `id`.

| Step | Column | Before (customer or view, import) | Function | After | Case |
| --- | --- | --- | --- | --- | --- |
| 1 | key | `id` and `incoming_id` | look for a key column in each | the view has 0, the customer 1, the import 1 | SG14-TRACE-KEY |
| 2 | ZIP | `87740`, `87740-0956` | `PostalCode = zip` | not equal | SG14-TRACE-ZIP |
| 3 | address | `443 Arroyo Rd`, `443 Arroyo Road` | `Address1 = address` | not equal | SG14-TRACE-ADDR |
| 4 | phone, raw | `575-555-0956` and `5755550956` | `=` on the raw import phone | table to table equal, view to raw not equal | SG14-TRACE-PHONE-RAW |
| 5 | phone, cleaned | `5755550956` and `575-555-0956` | `sg_phone(phone1)` on the import side | `5755550956` on both | SG14-TRACE-PHONE-CLEAN |
| 6 | company | `Mortimer Snedley Estate` on both | `=` | equal | SG14-TRACE-COMPANY |
| 7 | email | `mortimer.snedley@example.com` on both | `=` | equal | SG14-TRACE-EMAIL |
| 8 | decision | all eight scoring columns, both phones counted | one point for each column that agrees | 6 of 8 agree | SG14-TRACE-SCORE |

`sg_phone` is one small macro in the case setup, the idea of `REPLACE(TRANSLATE(...), ' ', '')`. Step 4 is the trap: the view cleaned its phone and the import did not. Step 5 is the repair. Step 8 is the decision: ZIP and address are the two columns that disagree.

(Look at step 6. What would the same step say for a customer with no company at all?)

## Compare the designs

The model offers more than one way to join the customers to the import. Each design joins on one column, and the count of pairs shows what that column can and can not do. The counts are over 508 customers and 34 import rows.

| Design | Pairs | Import rows found | Case |
| --- | --- | --- | --- |
| Raw tables, phone to phone | 40 | 28 | SG14-COUNT-RAW-PHONE |
| View phone to raw import phone | 0 | 0 | SG14-COUNT-VIEW-RAW |
| View phone to cleaned import phone | 40 | 28 | SG14-COUNT-VIEW-CLEAN |
| View email to import email | 38 | 26 | SG14-COUNT-EMAIL |
| View company to import company, with `=` | 5 | 5 | SG14-COUNT-COMPANY-EQ |
| View company to import company, `IS NOT DISTINCT FROM` | 13083 | 31 | SG14-COUNT-COMPANY-NDF |

Now the questions of the template, in words:

- **Matches found.** The raw join and the cleaned join both find 28 import rows. The raw join works only because the import phones happen to use the punctuation of the customers.
- **False matches.** The last row is the bad one: when two `NULL` companies count as equal, nearly every pair is "a match." The 13083 pairs are a join of empty with empty.
- **Missed matches.** The view against the raw import finds nothing, though the numbers are the same. The cleaning was done on one side only.
- **Cost to run.** Every design is one join. The last is the dearest, since it produces thousands of rows to throw away.
- **Easy to explain.** "The same phone" is easy to say. "Both companies are empty, so they match" tells you the design is wrong.

Pairs and rows differ: one import row can find several customers who share a phone.

## Exercises

Run the cases in the container shell with `python3 exercises/run.py --guide 14`. With `--show` it prints each query and its rows. `ok` means the result agrees. The file for the edit is in `study-guides/cases/14/`.

### Exercise 1: Edit a CSV and break the phone match

Build on chapter case NB14-C006-phone. Open `study-guides/cases/14/incoming_edit.csv`. It holds import row 8, and both phones now use dots: `575.555.0956`. Before you run them, **predict** how many view rows the original row 8 finds when its phone is cleaned with `sg_phone`, and how many the edited file finds. Then **check** both. Now make your own edit: **change** the phone to the form `(575) 555-0956` and see whether the cleaning copes. (Which characters does the macro know about, and which does it not?) Cases: SG14-EX1-ORIG, SG14-EX1-EDIT and SG14-EX1-PARENS.

### Exercise 2: Rejoin the view to the table

Build on chapter case NB14-C006-phone. The chapter joins the view back to the table on company and address, with `IS NOT DISTINCT FROM` for the company. Customer `id` 427 has no company. **Predict** how many view rows the join finds for 427 with that operator, and how many when you **change** it to a plain `=`. **Check** both, and then say why the first number is not 1. Cases: SG14-EX2-NDF and SG14-EX2-EQ.

### Exercise 3: Find the states that are not states

Build on chapter case NB14-C014. Import rows carry a `state`, and the reference table lists the valid ones. **Predict** how many import rows have a state that is not in the list when you write `state NOT IN (SELECT ...)`. Then **change** the test to `NOT EXISTS` and predict again. **Check** both, and name the import row that one test finds and the other does not. Cases: SG14-EX3-NOTIN and SG14-EX3-NOTEXISTS.

### Exercise 4: Count the ways to write a country

Build on chapter case NB14-C005. The view passes `country` through as it is. **Predict** how many different spellings of the country are in the 508 customers. Then **change** the query to map every spelling you find to one value with a `CASE`, and predict the count again. **Check** both. Cases: SG14-EX4-COUNTRY-RAW and SG14-EX4-COUNTRY-CLEAN.

### Exercise 5: Widen the state count

Build on chapter case NB14-C012-zero. The chapter lists the states with a `Total` of 0. **Change** the test to `Total < 3` and **predict** how many states you get before you run it. **Check** the count, and then decide if a state with 2 customers is a state with data or a state with luck. Case: SG14-EX5-STATES.

## Failure modes and boundaries

Each claim has a label and a case with the evidence.

1. **SQL rule.** A comparison with `NULL` is neither true nor false, so `=` drops rows where both sides are empty, and `IS NOT DISTINCT FROM` keeps them, often too many. Evidence: SG14-FM-NULLJOIN. It joins 508 customers back to the view three ways.
2. **SQL rule.** `NULL NOT IN (list)` is `NULL`, so a `WHERE` that uses it drops the row without a sound. Evidence: SG14-FM-NOTIN-NULL.
3. **DuckDB rule.** Column names are not case sensitive, so `LastName` and `lastname` are the same column. Evidence: SG14-FM-CASE. Check your own database, since SQL Server depends on its collation and some databases fold to lower case.
4. **This data.** The view has no key, and the pair of company and address does not make one. Six view rows share the address `443 Arroyo Rd`, and three distinct companies cover them. Evidence: SG14-FM-NOKEY.
5. **This data.** The import has six spellings of the country and one row with none. Evidence: SG14-FM-COUNTRY-IMPORT. A country column can not be a join column until someone cleans it.
6. **This data.** `CustomerCountByState` lists every state code, so four of its 51 rows count nothing, and the totals still add up to the 508 customers. Evidence: SG14-FM-ZERO-TOTAL.

## Dialect notes

The SQL Server original used `SELECT TOP 10` with no `ORDER BY`, so the rows were whichever the server liked. DuckDB uses `LIMIT`, and the cases add an `ORDER BY` for the same rows each time. The chapter ends with `information_schema.tables` and `information_schema.columns`. `IS NOT DISTINCT FROM` is standard SQL. In another database, look for it, or for a `COALESCE` trick, before you rely on `=` with a `NULL`.

## Connections

The model is the stage for every other chapter. The `NULL` rule of [Function Junction](../02-Function-Junction.ipynb) bites in the joins, and [Data Quality, or GIGO](../11-Data-Quality-Or-GIGO.ipynb) measures the same columns. [Tying It All Together](../12-Tying-It-All-Together.ipynb) builds its own normalized tables from this model.

## Self-check

1. Trace customer `id` 428 and import `incoming_id` 8 through the ZIP, the address and the phone. Which of the three agree before any cleaning, and which agree after the phone is cleaned?
2. Explain why the view `crm.NormalizedCustomer` can not be joined back to `crm.Customer` by a key, and say what the chapter uses instead.
3. A new import table has a `postal` column that holds `ZIP+4` values, and a `mobile` column with dots in the phones. Which columns of the view would you join on, and what must you clean on the import side first?
4. Which query would prove that a view has a row that no key can find? Write it, then compare it with the cases.
