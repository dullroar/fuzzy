# Study guide 02: Function Junction

*Core question:* Which function changes a value, which changes only its shape, and what does NULL do to each?

Chapter: [Function Junction](../02-Function-Junction.ipynb) · Answers: [answers/02.md](answers/02.md)

## What this guide is for

Chapter 02 is a tour of the small functions that every later chapter leans on. This guide picks four of them and puts them to work on one real pair of rows. When you finish, you can do these things:

- Sort a function into one of two kinds: it changes only the *shape* of a value (case, padding, spelling of a word), or it changes the *value* itself by throwing part of it away.
- Say what NULL does when it goes into a function, into `=`, and into `COALESCE`.
- Trace one pair of records through a cleanup, step by step, to a decision.
- Predict how a count moves when you remove one cleanup step or change the order of two.

Out of scope: dates, hashes and the other functions of the chapter. They do not help us compare addresses.

## Before you begin

Start the container and restore the practice copy of the data. The steps are on the page [docker/README.md](../docker/README.md), so I will not repeat them here. If you edit a CSV in an exercise, run `fuzzy-reset` afterwards to put it back.

One habit matters more than the rest: write your prediction down before you run anything. Keep the log in a file of your own, outside the repository. A guess you make after you see the answer is not a guess, and these functions are small enough that you will be tempted.

The words of this chapter:

- **Shape.** How a value is written: case, padding, which spelling of a word. Two values with the same meaning can have different shapes.
- **Value.** What the text says. A function that cuts or drops characters changes it.
- **Cleanup.** A function you apply to both sides before you compare.
- **NULL.** "We do not know." It is not an empty string and it is not zero.
- **Pair.** One row from each side of a join, which the join says are the same thing.

## The matching problem

This chapter compares two fields: the street address and the ZIP code. It compares them across two sources. `crm.Customer` is the customer table, and `staging.ImportCustomer` is a file from an import wizard. (It has no `id` column. The import has not met our keys yet, so we name its rows by what they hold.)

The dirt is of three kinds. The import spells the street as `Road` where the customer table says `Rd`. It writes the ZIP as nine characters, `87740-0956`, where the customer table keeps five. And in a few rows the import has a case difference, `443 Arroyo RD`. None of this is wrong, exactly. It is only *not the same shape*.

Look at customer `id` 3, the company with the address `443 Arroyo Rd` and the ZIP `87740`. Its import twin is the staging row with the address `443 Arroyo Road`, the ZIP `87740-0956` and no mobile phone. A person calls these the same place. A plain `=` on the raw text finds nothing at all. Both rows also have a missing phone, and that will matter in a minute.

## The rule to identify

The main technique of the chapter is the cleanup before the comparison. Answer the five questions for the rule "cut the ZIP to five characters, shorten `Road` to `Rd`, and put the text in upper case".

1. **What is compared?** The address and the five-digit ZIP of each side.
2. **What is normalized first?** The ZIP is cut with `LEFT`, the street word is replaced with `REPLACE`, and the case is fixed with `UPPER`.
3. **What counts as equal?** Two addresses are equal when the cleaned texts are character for character the same. Nothing is "close".
4. **What information is thrown away?** `UPPER` throws away the case, but nothing else. `LEFT` throws away the four digits after the dash, and you can not get them back. `REPLACE` throws away the difference between `Road` and `Rd`.
5. **Which mistake does the rule risk?** A false match, mostly. Two different people at one address look the same to this rule. A missed match is possible too, as exercise 2 shows.

That is also the answer to the core question. `UPPER` changes the shape and keeps the value. `LEFT` changes the value. `REPLACE` sits in between: it changes the shape only if the two words really mean the same street.

## Trace one pair

The pair is customer `id` 3 and the staging row with `443 Arroyo Road` and no phone. Do the table by hand first. Cover the last column, fill it in on paper, and then uncover it.

| Step | Value before | Function | Value after |
| --- | --- | --- | --- |
| 1 | `87740-0956` (staging ZIP) | `LEFT(..., 5)` | `87740` |
| 2 | `87740` (customer ZIP) | `LEFT(..., 5)` | `87740` |
| 3 | `87740` and `87740` | `=` | true |
| 4 | `443 Arroyo Road` (staging) | `REPLACE(..., ' Road', ' Rd')` | `443 Arroyo Rd` |
| 5 | `443 Arroyo Rd` (both sides) | `UPPER` | `443 ARROYO RD` on both sides |
| 6 | NULL phone and NULL phone | `=` | NULL, not true |
| 7 | NULL phone and NULL phone | `COALESCE(..., '')` then `=` | true |
| 8 | the pair | the join on address and ZIP | a match: one pair for this customer |

The cases are `SG02-TRACE-ZIP-STAGING` for step 1, `SG02-TRACE-ZIP-CRM` for step 2 and `SG02-TRACE-ZIP-EQ` for step 3. Step 4 is `SG02-TRACE-ADDR-REPLACE` and step 5 is `SG02-TRACE-ADDR-UPPER`. Steps 6 and 7 are `SG02-TRACE-PHONE-EQ` and `SG02-TRACE-PHONE-COALESCE`. The decision is `SG02-TRACE-DECISION`.

Look hard at steps 6 and 7. They give opposite answers about the same two missing phones. The decision in step 8 did not use the phone at all, and I think that is correct. A phone that is missing on both sides is not evidence that they agree.

## Compare the designs

Two designs match the import against the customers. The strict design joins on the raw address and the raw ZIP. The cleaned design applies the three cleanups of the rule to both sides. The last two columns count the pairs where both last names are known.

| Design | Pairs found | Staging rows matched | Last names agree | Last names differ | Last name unknown | Cost to run | Explain to a person |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Strict | 0 | 0 | 0 | 0 | 0 | one pass | easy, and useless |
| Cleaned | 64 | 29 | 37 | 13 | 14 | one pass and three function calls for each side of each row | easy: "same street, same ZIP" |

The counts come from `SG02-COUNT-STRICT`, `SG02-COUNT-CLEAN` and `SG02-COUNT-CLEAN-NAMES`.

Read the table with a skeptical eye. The strict design misses every pair. The cleaned design finds 29 of the 34 staging rows, which means five rows still have no match. It also finds 64 pairs for those 29 rows, because several customers live at one address. Thirteen of the pairs have two known last names that differ, so they are probably false matches for a *person*, though not for a *place*. Fourteen have a missing last name on one side. Notice that the three groups add up to 64, but only because I counted the NULL group on purpose. A plain `<>` would have lost it, and that is the whole lesson of this chapter showing up in a report.

## Exercises

Run the cases in the container shell with `python3 exercises/run.py --guide 02`. With `--show` it prints each query and its rows. `ok` means the result agrees.

### Exercise 1: Take out UPPER

**Predict** how many pairs the cleaned design finds if you remove `UPPER` from both sides. One staging row has the address `443 Arroyo RD`, so you expect the count to drop, but by how many? Then **change** the join and see. The case is `SG02-EX1-NO-UPPER`, and it builds on the chapter case `NB02-C129`. Which kind of function did you just remove, shape or value?

### Exercise 2: Edit the CSV

Copy `data/import_customers.csv` to a file of your own and put one space in front of the ZIP of the first `443 Arroyo Road` row (the one with no phone), so that it reads ` 87740-0956`. **Predict** the number of pairs for that row, and then whether wrapping the ZIP in `TRIM` repairs it. The case `SG02-EX2-CSV-SPACE` reads a ready-made edited copy at `study-guides/cases/02/import_customers_edit.csv`. It builds on the chapter case `NB02-C098`. Why does `LEFT(..., 5)` make the damage worse and not better?

### Exercise 3: Three kinds of equal

Join the staging phone to the customer `phone1` in three ways: with `=`, with `COALESCE` on both sides, and with `IS NOT DISTINCT FROM`. **Predict** the three counts, and say which two will agree. The case is `SG02-EX3-NULL-JOIN`, and it builds on the chapter case `NB02-C153`. Which of the three would you trust to confirm a match, and which one needs a second look?

### Exercise 4: Swap the order

Rewrite the cleanup as `REPLACE(UPPER(address), ' Road', ' Rd')`. It looks the same. **Predict** whether the count goes up, down or stays put, and then check. The case is `SG02-EX4-ORDER`, and it builds on the chapter case `NB02-C133`. What must be true about the text you search for, once the case is changed?

## Failure modes and boundaries

- **SQL rule.** `NULL = NULL` is not true. It is NULL, and a `WHERE` or a join keeps only the rows where the test is true. `IS NOT DISTINCT FROM` is the comparison that treats two NULLs as the same. Evidence: `SG02-FM-NULL-EQ`.
- **SQL rule.** A function with a NULL input gives NULL, and so does the join operator `||`. `COALESCE` is the way out, and it changes the question to "is it empty?". Evidence: `SG02-FM-NULL-FUNC`, built on the chapter case `NB02-C104`.
- **DuckDB rule.** `LEFT` with a negative length does not fail. It means "all but the last characters". SQL Server stops with an error. Check your own database before you trust a computed length. Evidence: `SG02-FM-NEG-LEFT`.
- **SQL rule.** `LEFT` of a NULL ZIP is NULL, so the three staging rows with no ZIP can never match on ZIP. Evidence: `SG02-FM-STAGING-NULL-ZIP`.
- **This data.** Every customer ZIP is exactly five characters with no spaces and none is missing. That is why `LEFT` is needed on the staging side only. Evidence: `SG02-FM-ZIP-CLEAN`.

## Dialect notes

The SQL Server original used `LEFT`, `REPLACE`, `UPPER` and `COALESCE` the same way, so the cleanup in this guide ports without change. Three differences are worth a look. A negative length in `LEFT` is an error in SQL Server and a result in DuckDB, as the failure mode above says. The default collation of SQL Server compares text without case, so the `RD` row would have matched there without `UPPER`, and exercise 1 would give another answer. And `IS NOT DISTINCT FROM` is standard SQL that DuckDB and PostgreSQL support, while SQL Server only added it in recent versions. In your own database, check how it compares text and what it does with NULL before you trust a count.

## Connections

Chapter 03 reuses `UPPER`, `TRIM` and `REPLACE` on names, and it has the same risk: a cleaned name can match a person it should not. Chapter 04 does for addresses what this guide did by hand, with a table of abbreviations in place of one `REPLACE`. Chapter 06 uses `REPLACE` and `TRANSLATE` to cut a phone number to its digits. Chapter 08 is about the characters that you can not see, and the space in exercise 2 is the mild form of that. Chapter 09 is where a missing phone becomes a signal that is allowed to say nothing. There is no course lab for this chapter yet.

## Self-check

1. Trace the staging ZIP `87740-0956` and the customer ZIP `87740` through `LEFT(..., 5)`. What is each value after the step, and are they equal?
2. Explain why `UPPER` and `LEFT` are different kinds of function, and what each one throws away.
3. A table of part numbers has `ab-12-X` and `AB-12-Y`. You apply `UPPER` and `LEFT(..., 5)` to both. Which mistake do you risk, and why?
4. What query would prove that no customer in `crm.Customer` has a ZIP that `LEFT(zip, 5)` would change?
