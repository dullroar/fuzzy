---
gist: "Read when: you want the week-by-week self-study course for the book, its study guides and the capstone lab, or you change the course order, pace or assessment."
---
# Curriculum

*Fuzzy Data Matching with SQL*: a 14-week self-study course.

This course does not change the book, the study guides or the labs. It puts them in an order, gives a pace, and tells you how to know that the work is done. You do not need a teacher. You need a log and some patience.

## Who this is for

You can write a `SELECT` with a `JOIN`. You want to match rows that should be equal and are not: the same person with two spellings of a name, an address with a long street word, a phone number with dots.

You need:

- Docker, and this repository on your computer.
- About 6 hours a week for 14 weeks (and a short week 0).

You do not need a database server, an account or SQL Server. Everything runs in DuckDB in one container. The container page [docker/README.md](../docker/README.md) shows how to start it.

## What you will be able to do

When you finish, you can:

1. Say what a query promises about rows and their order, and what it leaves to chance (weeks 1 and 2).
2. Clean a name, an address, an email address, a phone number and a date so that two spellings of one thing become equal, and say what you threw away (weeks 3 to 7).
3. Find the characters that you can not see, and remove only the ones that are not part of the value (week 8).
4. Use a field that is independent of the others to confirm or to reject a match (week 9).
5. Turn weak signals into one score with weights, and defend the weights and the threshold (weeks 10 and 12).
6. Measure the dirt in a column before you match, so that you know what a match can not find (week 11).
7. Run a complete match on a new list, and show that a stranger gets your result (weeks 12 to 14).

## How every week works

Each week has the same four steps. Do them in order.

1. **Read the chapter and run its cells.** Open the chapter notebook. Run each code cell in the container, and read the result before you go on.
2. **Trace by hand.** Open the study guide of the chapter. Do the trace of one pair of rows on paper, before you look at the values.
3. **Predict, then run.** Do the guide exercises. For each one, write your prediction first. Then run it. Then write what happened.
4. **Prove one claim.** Pick one claim from "Failure modes and boundaries" in the guide. Write a query that shows it, with your own words for what the result means.

Keep your log in a file in a folder of your own, outside this repository. Put the prediction in the log before you run anything. A guess that you make after you see the answer is not a guess. The answers are in `study-guides/answers/`. Open one only after you write your own.

Start the container as [docker/README.md](../docker/README.md) says. Run `fuzzy-reset` in the container when you want a clean practice copy of the data.

### How much to do

There are three tiers. Do the first one every week.

- **Required (about 6 hours).** The chapter and its cells, the guide's trace, and the first two guide exercises.
- **Choose one (about 2 hours).** The course lab of the week, or the other guide exercises. If a week has no lab, do the other exercises.
- **Optional.** The dialect notes in the guide, which you try against another database. The original SQL Server scripts in `Setup/`.

The 6 hours are an average. The chapters are not the same size. These are the counts of code cells:

| Size | Weeks (code cells) |
| --- | --- |
| Large | 1 (42), 2 (56), 10 (46) |
| Medium | 3 (21), 4 (19), 8 (26), 12 (30), 13 (36, two chapters) |
| Small | 0 (16), 5 (14), 6 (12), 7 (11), 9 (15), 11 (13) |

A guide has 4 or 5 exercises. Week 13 covers two chapters (13 and 14) and two guides, so it has the most exercises: 10. Give it two sittings. Give weeks 1, 2 and 10 more than one sitting too. If a week is small, use the time for the "Choose one" tier. I did not time a reader. Treat these numbers as a plan, and change the plan when your log shows that a week took more or less.

## Week by week

| Week | Question | Read | Do |
| --- | --- | --- | --- |
| 0 | Can you start the container, run one query, change one CSV value and restore it? | [00 Preface](../00-Preface.ipynb) (16 code cells), [docker/README.md](../docker/README.md) | Start the container. Run one query, change one value in a CSV, run the query again, run `fuzzy-reset`. Lab: [00-Setup-Scripts.sql](../Course/Lab-Files-For-Students/00-Setup-Scripts.sql). The [README of the lab files](../Course/Lab-Files-For-Students/README.md) tells you how to run them from the student zip. |
| 1 | What does a query promise about rows and their order, and what does it leave to chance? | [01 A SELECT Review](../01-A-SELECT-Review.ipynb) (42), [guide 01](../study-guides/01-select-review.md) | 4 exercises in the guide. Labs: [02a-Lab-SELECT-and-CTEs.sql](../Course/Lab-Files-For-Students/02a-Lab-SELECT-and-CTEs.sql), [04a-Lab-CASE-and-JOIN-.sql](../Course/Lab-Files-For-Students/04a-Lab-CASE-and-JOIN-.sql) |
| 2 | Which function changes a value, which changes only its shape, and what does NULL do to each? | [02 Function Junction](../02-Function-Junction.ipynb) (56), [guide 02](../study-guides/02-functions.md) | 4 exercises in the guide. Lab: [08a-Lab-SQL-Functions.sql](../Course/Lab-Files-For-Students/08a-Lab-SQL-Functions.sql) |
| 3 | When are two names the same person? | [03 Names, Names, Names](../03-Names-Names-Names.ipynb) (21), [guide 03](../study-guides/03-names.md) | 4 exercises in the guide. Lab: [09a-Lab-Parsing-Names.sql](../Course/Lab-Files-For-Students/09a-Lab-Parsing-Names.sql) |
| 4 | Which part of an address names a place, and which part is only spelling? | [04 Location, Location, Location](../04-Location-Location-Location.ipynb) (19), [guide 04](../study-guides/04-locations.md) | 4 exercises in the guide. Lab: [10a-Lab-Parsing-Addresses.sql](../Course/Lab-Files-For-Students/10a-Lab-Parsing-Addresses.sql) |
| 5 | Which date did the text mean? | [07 Dates, Dates, Dates](../07-Dates-Dates-Dates.ipynb) (14), [guide 07](../study-guides/07-dates.md) | 4 exercises in the guide. The course has no date lab, so use the other exercises for "Choose one". |
| 6 | Which parts of an email address matter for a match? | [05 Email](../05-Email.ipynb) (12), [guide 05](../study-guides/05-email.md) | 4 exercises in the guide. The course has no email lab, so use the other exercises for "Choose one". |
| 7 | What is left of a phone number when you keep only the digits? Midpoint check. | [06 Phone Numbers](../06-Phone-Numbers.ipynb) (11), [guide 06](../study-guides/06-phone-numbers.md) | 4 exercises in the guide. Lab: [11a-Lab-Parsing-Phone-Numbers.sql](../Course/Lab-Files-For-Students/11a-Lab-Parsing-Phone-Numbers.sql). Then the midpoint check in "Assessment". |
| 8 | Which characters are in the field that you can not see? | [08 Bad Characters](../08-Bad-Characters.ipynb) (26), [guide 08](../study-guides/08-bad-characters.md) | 5 exercises in the guide. Lab: [12a-Lab-COLLATE.sql](../Course/Lab-Files-For-Students/12a-Lab-COLLATE.sql) |
| 9 | Which independent fields can confirm a match, and which can reject one? | [09 Orthogonal Data](../09-Orthogonal-Data.ipynb) (15), [guide 09](../study-guides/09-orthogonal-data.md) | 4 exercises in the guide. Lab: [14a-Lab-Orthogonal-Data.sql](../Course/Lab-Files-For-Students/14a-Lab-Orthogonal-Data.sql) |
| 10 | How do weights turn weak signals into a decision, and where is the threshold? | [10 The Big Score](../10-The-Big-Score.ipynb) (46), [guide 10](../study-guides/10-scoring.md) | 4 exercises in the guide. Lab: [15a-Lab-Scoring.sql](../Course/Lab-Files-For-Students/15a-Lab-Scoring.sql) |
| 11 | How do you measure the dirt before you match? | [11 Data Quality, or GIGO](../11-Data-Quality-Or-GIGO.ipynb) (13), [guide 11](../study-guides/11-data-quality.md) | 5 exercises in the guide. The student folder has no data quality lab, so use the other exercises for "Choose one". |
| 12 | Does the whole pipeline find the right pairs, and can you explain each one? | [12 Tying It All Together](../12-Tying-It-All-Together.ipynb) (30), [guide 12](../study-guides/12-pipeline.md) | 5 exercises in the guide. For "Choose one", repeat your week 10 lab with what you learned. |
| 13 | When is a query result the next query, and what in the model makes matching hard? | [13 Code Is Data Too](../13-Code-Is-Data-Too.ipynb) (28), [guide 13](../study-guides/13-code-is-data.md), [14 Data Model](../14-Data-Model.ipynb) (8), [guide 14](../study-guides/14-data-model.md) | 5 exercises in each guide. Labs: [16a-Lab-JSON.sql](../Course/Lab-Files-For-Students/16a-Lab-JSON.sql), [17d-Lab-Generating SQL.sql](<../Course/Lab-Files-For-Students/17d-Lab-Generating SQL.sql>). Do the required tier in two sittings. |
| 14 | Can a stranger run your match and get your result? | All chapters. [Capstone data](../data/capstone/README.md) | Lab: [18a-Lab-Capstone.sql](../Course/Lab-Files-For-Students/18a-Lab-Capstone.sql). See "The capstone". |

The numbers in brackets are the code cells of the chapter. Week 13 has two chapters: 28 and 8 code cells, so 36 in all.

The weeks follow the order of the book: dates come before email.

## The capstone

**What you get.** The folder `data/capstone/` has `incoming.csv`, a list of 41 people from a partner, and `truth.csv`, the answer key. All values are synthetic. The list has 29 true matches to the customers, 8 people who match nobody, and 4 traps: a household member with the same address and phone, and a child with the name of the parent. Do not open `truth.csv` before you finish.

**What you make.** Open [18a-Lab-Capstone.sql](../Course/Lab-Files-For-Students/18a-Lab-Capstone.sql). It loads the list and gives the shape of the result: `incoming_id`, `customer_id` and `score`. You write:

- A scoring query. Use the cleaning from the earlier weeks.
- A threshold.
- A short defense of each weight: why this field, why this size, and which mistake it risks.

**How you check it.** Finish the lab first. Then run the check query in [data/capstone/README.md](../data/capstone/README.md) on the matches of your Exercise 2. It reads `truth.csv` and reports the found, missed and false rows. (The command `python3 exercises/run.py --course capstone` checks the reference solution, not your work. The student zip has no `truth.csv`, so it can not run this check.)

For a reference: the reference solution of the course, with the threshold at 85, finds 29 of 29, misses 0 and reports 0 false rows. A naive exact match on the name finds 8 of 29. If your exact match finds about 8, your starting point is right. Do not compare your weights with the reference before you finish. The solution is [18b-Lab-Capstone-Solutions.sql](../Course/Lab-Solutions/18b-Lab-Capstone-Solutions.sql).

**What a pass is.** Three things, all three:

1. You find at least 26 of the 29 true matches.
2. You report no row of the "matches nobody" kind, and at most 1 trap.
3. Each weight has a defense in your words, and a stranger who runs your query on a fresh practice copy gets your result.

## Assessment

Rate yourself on each row. Use the level you can show with your log, not the level you hope for.

| | Level 1: not yet | Level 2: good | Level 3: strong |
| --- | --- | --- | --- |
| Correct result | The query runs, but you can not say why the count is right. | The count is right, and you traced one pair by hand to show it. | The count is right, and you can say which rows are missed and which are false. |
| Prediction habit | You write the prediction after you run. | You write it before, for most exercises. | You write it before, every time, and you study the ones that were wrong. |
| Evidence for claims | You state a rule and give no query. | Each claim has a query. | Each claim has a query, a label (SQL rule, DuckDB rule or this data) and a case that fails when it is false. |
| Explanation to a person | You repeat the words of the book. | You explain one match in your own words. | You explain a match, a miss and a false match to a person who does not know SQL. |

**Midpoint check (after week 7).** Pick one name, one address and one phone number from the data. For each, write the cleaned form, the rule you used and the mistake the rule risks. Then match one pair of rows by name, address and phone together. If you can not do it from your log and the guides, repeat weeks 3, 4 and 7 before you go on.

**Final check.** The capstone. Rate all four rows again, and compare with your first rating at the midpoint.

## If you get stuck

1. Run `fuzzy-reset` to restore the practice copy. A CSV edit that you forgot is the most common cause.
2. Read the error text, all of it. The chapters show the real errors of DuckDB.
3. Run `fuzzy-check` and find the case ID of the exercise (for example `SG03-...`). The case tells you which result moved.
4. Compare with the answer file `study-guides/answers/NN.md` for the week, after you write your own answer. Read the line for your exercise, not the whole file.
5. Open a lab solution in `Course/Lab-Solutions/` only after you finish the lab. The capstone solution is the last thing you open.

## Scope

This course does not teach:

- **Statistics of record linkage.** It does not teach match probabilities, or the estimation of the error rate of a match. It teaches how to count found, missed and false matches in a list that has an answer key.
- **Machine learning matchers.** The weights are chosen by you and defended in words. Nothing is trained.
- **Performance tuning.** The data is small. It does not teach indexes, blocking or the cost of a join over millions of rows.
