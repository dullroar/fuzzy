# Study guide 10: The Big Score

*Core question:* How do weights turn weak signals into a decision, and where is the threshold?

Chapter: [The Big Score](../10-The-Big-Score.ipynb) · Answers: [answers/10.md](answers/10.md)

## What this guide is for

When you finish this guide, you can do these things:

- Explain why five weak signals can decide a match when no single one can.
- Score one pair of records by hand, one attribute at a time, and say which attribute lost a point.
- Predict how a threshold moves the count of found pairs, wrong pairs and missed pairs.
- Change a weight and say which pairs gain a point and which pairs only look better.
- Write the query that shows where a score came from.

Out of scope: how each attribute is cleaned (chapters 3 to 8) and how to measure the dirt (chapter 11).

## Before you begin

Start the container and restore the practice copy of the data. The steps are in [docker/README.md](../docker/README.md).

Write your prediction down before you run anything. A score you guess after you see the table is not a guess. Keep your log in a file outside the repository.

One thing differs from the chapter. The chapter adds up the points of a customer against the whole import table at once. Here we score one *pair* at a time, one customer row and one import row, so every score has a single import row to blame. The cases build a view named `PairScore` for you.

The words of this chapter:

- **Signal.** One comparison that says "these two rows agree here." It is weak, because many people can agree on one field.
- **Weight.** The number of points a signal adds when it agrees. The chapter starts with 1 for each.
- **Score.** The sum of the weights of the signals that agree for one pair.
- **Threshold.** The score at or above which we call a pair a match. The data does not set it. You do.
- **Near miss.** A pair with a score just under the top, where one signal failed.

## The matching problem

This chapter compares five attributes of a customer and an import row: last name, the first letter of the first name, the first ten characters of the address, the first five characters of the ZIP code, and the phone with the dashes taken out. None of them is clean enough to decide alone. A household shares a last name. Some phones have no area code, and some ZIP codes are missing.

Look at customer `id` 103, Novella Degroot of Hilo, and the import row with `incoming_id` 14, Novella Degroot-Smith at the same street address. The address, the ZIP code and the phone agree, and the last name does not. A person says "same woman, new hyphenated name." An `=` says no. We use this pair all the way through.

## The rule to identify

The main technique is a sum of weights over a set of signals, then a cut at a threshold. Answer the five questions for it.

1. **What is compared?** Five attributes, each in its own way: the whole last name, the first letter of the first name, the first ten characters of the address, the first five characters of the ZIP code, and the digits of the phone.
2. **What is normalized first?** The ZIP code, the first name and the address are cut short, and the phone loses its punctuation. A missing value is not a mismatch (more on that below).
3. **What counts as equal?** Each signal says yes or no, and a yes adds its weight. Only the sum meets the threshold.
4. **What information is thrown away?** Which attribute failed. A 4 that lost the last name and a 4 that lost the first name are both a plain 4. The reasons list brings that back.
5. **Which mistake does the rule risk?** Both. A low threshold finds a false match (two people in one household). A high threshold finds a missed match (a real person with one bad field). Moving the line trades one for the other, and it never removes both.

Write your own answers in your log before you open the answer file.

## Trace one pair

The pair is customer `id` 103 and import `incoming_id` 14, with every weight at 1. Do the table by hand first. Cover the last column, fill it in on paper, and then uncover it. Each value has a case that proves it.

| Step | Values before | Function | Value after | Case |
| --- | --- | --- | --- | --- |
| 1 | `'Degroot'` and `'Degroot-Smith'` | `=` | no point (false) | SG10-TRACE-LAST |
| 2 | `'Novella'` and `'Novella'` | `LEFT(x, 1)`, then `=` | `'N'` and `'N'`, one point | SG10-TRACE-FIRST |
| 3 | the two street addresses | `LEFT(x, 10)`, then `=` | `'303 N Radc'` twice, one point | SG10-TRACE-ADDR |
| 4 | `'96720'` and `'96720-4775'` | `LEFT(x, 5)`, then `=` | `'96720'` twice, one point | SG10-TRACE-ZIP |
| 5 | `'808-555-4775'` twice | `digits(x)`, then `=` | `'8085554775'` twice, one point | SG10-TRACE-PHONE |
| 6 | the four points | `SUM(weight)` | a score of 4 | SG10-TRACE-SUM |
| 7 | the score 4 | compare with the threshold | a match at a threshold of 4, no match at 5 | SG10-TRACE-DECISION |

Step 1 is the loss. Steps 2 to 5 each cut before the `=`, and the cut is where the fuzziness lives: step 4 is a match only because we threw away the four digits after the dash. Step 7 is the decision, and it depends on a number that I chose and that you can change. (Is a 4 a match? Whose job is it to pick?)

## Compare the designs

The *strict* design wants all five signals to agree, a score of 5. The *scored* design accepts a score of 4 or more. The test is every customer row against every import row, which is 17,272 pairs (SG10-FM-GAP). I judged by eye the 54 pairs that score 3 or more, and the three company pairs too. By my judgment 39 pairs are real matches (SG10-CMP-TRUTH). That judgment is mine, and it is the weak part of any table like this.

| Design | Pairs found | Real matches found | Wrong pairs | Real matches missed | Case |
| --- | --- | --- | --- | --- | --- |
| Strict, score of 5 | 30 | 30 | 0 | 9 | SG10-CMP-STRICT |
| Scored, score of 4 or more | 41 | 35 | 6 | 4 | SG10-CMP-T4 |

The questions of the template, in words:

- **Matches found.** The scored design finds five real matches that the strict design drops, such as the Degroot pair of the trace.
- **False matches.** The strict design has none. The scored design has six: Blanche Snedley against a Mortimer, or the other way round. They share an address, a ZIP code, a phone and a last name.
- **Missed matches.** The strict design misses nine. The scored design misses four: three company rows and Kanisha Waycott.
- **Cost to run.** The same join for both. The scored design adds five comparisons and a sum for each pair, which is nothing at 17,272 pairs.
- **Easy to explain.** Strict is a one-line rule. The scored design needs the *reasons* column, and it earns its keep: "four of five agree, and the last name did not" is a sentence a person can check.

## Exercises

Run the cases in the container shell with `python3 exercises/run.py --guide 10`. With `--show` it prints each query and its rows. `ok` means the result agrees.

### Exercise 1: Move the threshold

Build on chapter case NB10-C035-ties. Before you run it, **predict** how many wrong pairs you get if you lower the threshold from 4 to 3, and then to 2. Then **change** only the number after `Score >=` and **check** the counts. (The chapter says the cut-off is "somewhere above 2." Do you agree?) Cases: SG10-EX1-T3 and SG10-EX1-T2, compared with SG10-CMP-T4.

### Exercise 2: Raise the weight of the phone

Build on chapter case NB10-C047-w5. The chapter gives `MobilePhone` a weight of 5, so the top score is 9. Before you run it, **predict** the new score of the trace pair, and the new score of customer 426 (Blanche Snedley) against import row 7 (Mortimer Snedley). Then **change** the weight in the `weights` table and **check** both scores, and the counts at a threshold of 8. Which pair gains more from the heavy phone? Cases: SG10-EX2-W1 (before), SG10-EX2-HOUSE and SG10-EX2-W5.

### Exercise 3: Edit a CSV and watch a score move

Open `study-guides/cases/10/incoming_edit.csv`. It holds three import rows with edits: row 11 has `13th` in the address, row 28 has the first name `Lori`, and row 29 has an area code and a ZIP code that the original lacks. **Predict** the score of each row against its customer before and after the edit, and which one passes that failed before. Then run the cases and **check** the scores and the reasons. Then make an edit of your own: change a letter of the last name in row 29, and watch what happens to its score and its reasons. Cases: SG10-EX3-BEFORE, SG10-EX3-AFTER and SG10-EX3-REASONS, built on NB10-C035-nearmiss.

### Exercise 4: One score, two rows

Build on chapter case NB10-C035. The chapter scores a customer against the whole import table, so the points can come from different import rows. **Predict** how many of the five attributes customer 508 (Jerry Zurcher) matches somewhere in the import table, and how many the best single import row matches. Then **check** which import rows give the first name. Cases: SG10-EX4-MIX and SG10-EX4-SOURCES.

## Failure modes and boundaries

Each claim has a label and a case with the evidence.

1. **SQL rule.** A comparison with `NULL` is not true, so a missing value adds no points and subtracts none. Evidence: SG10-FM-NULL scores a company customer with no name against a company import row. The name comparison gives `NULL`, and the pair still scores 2 on the address and the ZIP code.
2. **SQL rule.** A weight can not repair a field that is missing. Evidence: SG10-FM-COMPANY counts three company pairs that are real matches and score only 2. No threshold of 3 or more finds them, and a threshold of 2 admits 34 wrong pairs (SG10-EX1-T2).
3. **DuckDB rule.** `CAST(zip AS VARCHAR(5))` does not cut in DuckDB the way it did in SQL Server. Evidence: SG10-FM-ZIPCUT shows a direct copy of the original giving `-0956` and `LPAD(LEFT(zip, 5), 5, '0')` giving `87740`. Check how your own database treats a cast to a short string.
4. **This data.** Two people can agree on four attributes. Evidence: SG10-EX2-HOUSE gives Blanche against Mortimer the same score as the real Degroot pair when the phone is heavy. They share a household, and no weight on a shared field separates them.
5. **This data.** The scores have a gap, which is why the threshold looks easy. Evidence: SG10-CMP-DIST shows 30 pairs at 5, 11 at 4, 13 at 3, 19 at 2 and 923 at 1. Your data may have no gap.
6. **SQL rule.** A sum over a join counts rows, so you must decide what a "match" is before you sum. Evidence: SG10-EX4-MIX, where a customer reaches a 5 only by borrowing a point from another import row.

## Dialect notes

The SQL Server original used `TOP 10`, `HASHBYTES('MD5', ...)`, `STRING_AGG` with no order and `+` to join strings. DuckDB uses `LIMIT`, `md5_number_lower`, `STRING_AGG(x, ',' ORDER BY x)` and `||`. It sorts `NULL` last in an ascending sort, where SQL Server sorted it first, so the chapter says `NULLS FIRST` when the order matters. The cases of this guide use a small macro, `digits()`, that strips the dashes, the brackets and the spaces from a phone. In another database, check how it sorts `NULL` and whether a view keeps its `ORDER BY` (DuckDB does not).

## Connections

The five signals are the work of chapters 3 to 8: names, addresses, phone numbers and the characters in between. Chapter 9 gives you attributes that can reject a match as well as confirm one, and a rejection is a negative weight. Chapter 11 measures the dirt. Chapter 12 runs the whole pipeline.

## Self-check

1. Trace customer 508 (Jerry Zurcher) against import row 30 (Gerald Zurcher) with every weight at 1. Which attribute loses its point, and what is the score?
2. Explain why a score of 4 can be a match for one pair and a mistake for another.
3. You have a list of ten thousand donors and a list of event guests, with an email address, a postal code and a last name in each. Which weights would you give, and how would you find the threshold?
4. Which query would prove that a customer's score of 5 comes from more than one import row? Write it, then compare it with the cases.
