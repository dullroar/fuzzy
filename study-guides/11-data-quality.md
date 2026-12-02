# Study guide 11: Data Quality, or GIGO

*Core question:* How do you measure the dirt before you match?

Chapter: [Data Quality, or GIGO](../11-Data-Quality-Or-GIGO.ipynb) · Answers: [answers/11.md](answers/11.md)

## What this guide is for

When you finish this guide, you can do these things:

- Explain why a count of bad rows is more useful than a query that hides them.
- Write a data quality (DQ) test for a column that does not trip on `NULL`.
- Trace one record through a test and say which step turns a good value into a bad one.
- Predict which measure moves when you break one value in a copy of the data.
- Write the query that proves a claim about the dirt in a column.

Out of scope: how to repair the dirt (chapters 3 to 8) and how to score a near match (chapter 10). Here we only ask how much dirt there is, and where.

## Before you begin

Start the container and restore the practice copy of the data. The steps are on the page [docker/README.md](../docker/README.md), and I will not repeat them here. Do that first and come back.

Write your prediction down before you run anything. A guess you make after you see the answer is not a guess. Keep your log in a file outside the repository.

The words of this chapter:

- **Measure.** A count of the rows that fail a test, next to the count of rows tested.
- **Test.** A condition that says what a good value looks like, for example "five digits."
- **Shape.** What a value looks like, as opposed to what it means. A test can check shape only.
- **Staging.** A copy of the data in your own schema, where you can clean and break things without a risk.
- **Tripwire.** A test that turns each bad row into one clear message for a person who can fix it.

## The matching problem

This chapter does not compare one field. It looks at the fields you are about to compare, and asks which of them you can trust. The practice data has two kinds of material. The first is a tiny table of six student grades, where the dirt is easy to see: `H` and `Dropped` are not letter grades. The second is the customer table, `crm.Customer`, with 508 rows, where the dirt is hard to see, because there is almost none.

So we make some. Take the customer with `id` 1, a company row in Jefferson City. Its ZIP code is `65101`. Now picture a copy of the table in which someone typed a capital letter `O` in place of the zero, so that the same row has `6O601`. The two values look alike on the screen, and only one of them is a ZIP code. The question of the chapter is how you would notice, if the table had half a million rows.

## The rule to identify

The main technique of this chapter is measure first: write a test for each field, count the rows that fail, and report the count before you match. Answer the five questions for it.

1. **What is compared?** Each value against a description of a good value: a list of allowed grades, or a pattern for five digits.
2. **What is normalized first?** Nothing, and that is the point. You measure the data as it arrived. If you clean first, you measure your cleaning.
3. **What counts as equal?** Here "equal" means "passes the test." A value passes when it is in the list or fits the pattern.
4. **What information is thrown away?** Almost none, if you only count. A query that swaps a bad value for a blank throws away the value, and with it the reason.
5. **Which mistake does the rule risk?** A missed failure, when the test is too loose or does not handle `NULL`. A false alarm, when the test is too strict. Neither one is a match error yet, but both of them become one later.

Write your own answers in your log before you open the answer file.

## Trace one pair

The pair is customer `id` 1 and the same row in a copy where the ZIP code is `6O601`. Do the table by hand first. Cover the last column, fill it in on paper, and then uncover it. Each value has a case that proves it.

| Step | Value before | Function | Value after | Case |
| --- | --- | --- | --- | --- |
| 1 | the ZIP of `id` 1 in the original and in the copy | read both | `65101` and `6O601` | SG11-TRACE-ZIP |
| 2 | the same two ZIP codes | `length` | 5 and 5 | SG11-TRACE-LEN |
| 3 | the same two ZIP codes | `regexp_matches(zip, '^[0-9]{5}$')` | true and false | SG11-TRACE-REGEX |
| 4 | the result of step 3 | `zip IS NULL OR NOT ...` | false and true | SG11-TRACE-TEST |
| 5 | every row of each table | `count(*) FILTER (WHERE test)` | 0 and 1 | SG11-TRACE-MEASURE |
| 6 | the measure of the copy | rows tested, rows failed, percent | 508, 1 and 0.2 | SG11-TRACE-DECISION |

Step 2 is the trap. The two values have the same length, so a length check says that nothing is wrong. Step 3 is where the letter shows, because the pattern asks for digits only. Step 4 adds the `NULL` branch, and I will tell you why in a moment. Step 6 is the decision: one row in 508 fails, and the right action is to report it, not to fix it quietly.

(Look at step 4 once more. Why does the test say `zip IS NULL OR NOT regexp_matches(...)`, when the pattern alone seems to say it all? The failure modes below answer that.)

## Compare the designs

There are three ways to deal with the two bad grades of the chapter. The test input is six made-up grades: `A`, `B`, `D`, `F`, `H` and `Dropped`. Each count comes from the case in the last column.

| Design | Rows kept | Bad rows you can still see | Case |
| --- | --- | --- | --- |
| Blank out the bad value | 6 | 0 (2 blanks) | SG11-COUNT-BLANK |
| Filter out the bad rows | 4 | 0 | SG11-COUNT-FILTER |
| Measure and report | 6 | 2 (33.3 percent) | SG11-COUNT-MEASURE |

Now the questions of the template, in words:

- **Matches found.** None of the three designs matches anything. What differs is what the next step, the match, receives: six rows with two holes, four rows, or six rows with a count that warns you.
- **False matches.** A blank is a value. Two students with a blank grade look equal, and a join on the grade would pair them.
- **Missed matches.** Filtering drops two students from the match for good, and nobody is told.
- **Cost to run.** All three are one scan. Measuring costs one more column of counts, and that is cheap.
- **Easy to explain.** Measuring wins. "Two of six grades are not A to F" is a sentence a person can act on. "We blanked them" is a sentence that ends the conversation.

## Exercises

Run the cases in the container shell with `python3 exercises/run.py --guide 11`. With `--show` it prints each query and its rows. `ok` means the result agrees. The file for the edit is in `study-guides/cases/11/`.

### Exercise 1: Move the allowed list

Build on chapter case NB11-C014-measure. Before you run it, **predict** which count moves if you remove `'D'` from the list `('A', 'B', 'C', 'D', 'F')`, and what the new percent is. Then **change** the list and **check** the three numbers. (Is a test that fails a real grade a bad test, or a good measure of a bad rule?) Case: SG11-EX1-NOD.

### Exercise 2: Edit a CSV and watch the measure move

Open `study-guides/cases/11/zip_edit.csv`. It has five customers with a ZIP code and a state. **Predict** how many ZIP codes and how many states fail the tests of the chapter. Then run the measure and **check** it. Now make your own edit: put `80301` in row 2 and `NM` in row 3, and run the measure again. Do both counts go down by the number that you expected? Cases: SG11-EX2-DIRTY and SG11-EX2-FIXED, built on NB11-C014-customer-measure.

### Exercise 3: Break the state, not the ZIP

Build on chapter case NB11-C014-customer-copy-measure. In a copy, give customer 1 the state `Illinois`. **Predict** which of the two measures moves, and which stays at zero. Then **check** both for the original and the copy. Case: SG11-EX3-STATE.

### Exercise 4: Make the test miss a bad row

Take the ZIP test without its `IS NULL` branch. **Predict** how many bad ZIP codes it finds if customer 1 has no ZIP code at all. Then **change** the test to include `zip IS NULL OR`, and **check** both counts in one row. Case: SG11-EX4-NULLZIP.

### Exercise 5: Count a slice

Build on chapter case NB11-C048. The chapter keeps the first ten customers by last name, and then looks at three area codes. **Predict** how many of the ten are left if you keep only area code 847. Then **change** the list and **check** the count. Case: SG11-EX5-AREA.

## Failure modes and boundaries

Each claim has a label and a case with the evidence.

1. **SQL rule.** `NOT IN` is not true for a `NULL`, so a plain test never counts a missing value. Evidence: SG11-FM-NULL counts the same three grades with and without the `IS NULL` branch.
2. **SQL rule.** A test of shape can not tell a wrong value from a right one. Evidence: SG11-FM-SHAPE shows `60610` passing, and it is a well-formed ZIP that may belong to nobody you know.
3. **DuckDB rule.** `regexp_matches` finds the pattern anywhere in the text, unless you anchor it with `^` and `$`. Evidence: SG11-FM-ANCHOR. Check your own database, because the default differs from one product to the next.
4. **This data.** The customer table has no bad ZIP codes and no bad states. Evidence: SG11-FM-CLEAN counts 508 rows, and only the email column has missing values. The dirt of this guide is made on purpose.
5. **This data.** Three of the four missing emails belong to rows that also have no name. Evidence: SG11-FM-NOEMAIL. So a missing email here is mostly a symptom of a company row.

## Dialect notes

The SQL Server original used `sys.columns` and `SELECT ... INTO` for the staging tables, and `GETDATE()` for the stamp on a backup name. DuckDB has `information_schema.columns`, `CREATE TABLE ... AS SELECT` and `now()`. Its `count(*) FILTER (WHERE ...)` replaces the `SUM(CASE ...)` idiom, and it reads more like the sentence you are trying to say. For a pattern test, look at the regular expression function of your own database, and look at whether it is anchored by default.

## Connections

A measure is the first step of the rule "clean, then compare" from chapter 8, and chapters 3 to 7 give you the repairs for each kind of dirt you count here. The weights of chapter 10 only make sense if the inputs passed a test like these. Chapter 12 puts the measure at the start of the pipeline. Read [Bad Characters](../08-Bad-Characters.ipynb) when you want to see how to find the dirt that does not show.

## Self-check

1. Trace customer `id` 1 and its copy with `6O601` through the test. What are the two values of the test, and the measure of each table?
2. Explain why a query that replaces a bad grade with a blank makes the match worse, even though it makes the list look clean.
3. A new table has a `birth_year` column with the values 1975, 989, 2087, a missing value and 2001. What does your measure say, and how many rows fail?
4. Which query would prove that a ZIP test lets a missing value slip through? Write it, then compare it with the cases.
