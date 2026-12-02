# Study guide 01: A SELECT Review

*Core question:* What does a query promise about rows and their order, and what does it leave to chance?

Chapter: [A SELECT Review](../01-A-SELECT-Review.ipynb) · Answers: [answers/01.md](answers/01.md)

## What this guide is for

Chapter 01 looks like a warm-up, and it is. It is also where two habits start that the whole book leans on: knowing what a query *promises*, and knowing what happens to a row that has a `NULL` in it. When you finish this guide, you can do these things:

- Say which parts of a result a `SELECT` guarantees, and which parts it leaves to chance.
- Write an `ORDER BY` that gives the same rows on every run, and show why a tie breaks a `LIMIT`.
- Trace a pair of rows through a join by hand, and say why two `NULL`s do not make a match with `=`.
- Predict a row count before you run the query, and explain a miss.

Out of scope: window functions, performance, and anything about fuzzy comparison. That starts in chapter 02.

## Before you begin

Start the container and restore the practice copy of the data. The steps are on the page [docker/README.md](../docker/README.md), so I will not repeat them. Do that first, and come back.

One habit matters more than the rest: write your prediction down before you run anything. A guess you make after you see the answer is not a guess. Keep the log in a file of your own, outside the repository.

The words of this chapter:

- **Row.** One record of a table. A result set is a set of rows, and a set has no order of its own.
- **Tie.** Two rows that the sort key can not tell apart.
- **`NULL`.** "No value." It is not zero and not an empty string.
- **Three-valued logic.** A test gives `TRUE`, `FALSE` or `NULL`. A join or a `WHERE` keeps a row only on `TRUE`.
- **Candidate pair.** One row from each side that a join puts together.

## The matching problem

This chapter compares two things. The first is the customer master (`crm.Customer`) against the incoming list (`dbo.PotentialMatches`), by last name and first name. The second is the plain order of rows in a result. The dirt is not a typo this time. It is a missing value: three rows on each side are companies, so they have a company name and no personal name at all.

Look at customer `id` 1 and incoming row `incoming_id` 1. Both are Acme Corp, at the same street address, and both have `NULL` in the last name and the first name. Any person would say these two rows are the same company. Now join the tables on the two names with `=`, and watch what happens to that pair. (It vanishes. Nothing fails, no error, and the other 32 pairs look fine.)

## The rule to identify

The main technique of this chapter is the join on a name. Answer the five questions for it, and write your own answers before you open the answer file.

1. **What is compared?**
2. **What is normalized first?**
3. **What counts as equal?**
4. **What information is thrown away?**
5. **Which mistake does the rule risk, a false match or a missed match?**

Do it twice. Once for the join with `=`, and once for the join with `IS NOT DISTINCT FROM`. The two rules have different answers to question 3, and so to question 5. That is the point of the chapter.

## Trace one pair

The pair is customer `id` 1 and `incoming_id` 1. Do the table by hand first: cover the last column, write what you expect, and then uncover it.

| Step | Value before | Function | Value after |
| --- | --- | --- | --- |
| 1 | customer 1, `last_name` | read | `NULL` |
| 2 | incoming 1, `last_name` | read | `NULL` |
| 3 | `NULL` and `NULL` | `=` | `NULL` |
| 4 | the `ON` result `NULL` | join keeps a pair only on `TRUE` | 0 pairs kept |
| 5 | `NULL` and `NULL` | `IS NOT DISTINCT FROM` | `TRUE` |
| 6 | incoming 1, names only | join with step 5 | customers 1, 2 and 3 |
| 7 | incoming 1, names and company | join with step 5 on three columns | customer 1 |

The cases `SG01-TRACE-NULLS` (steps 1 and 2), `SG01-TRACE-EQ` (3), `SG01-TRACE-ON` (4), `SG01-TRACE-NDF` (5), `SG01-TRACE-CANDIDATES` (6) and `SG01-TRACE-COMPANY` (7) hold these values. Step 6 is the surprise. The decision is "match", and it is right for customer 1, but the same test also pairs Acme Corp with two other companies. Why? (Look at what the test compares, and at what it does not.)

## Compare the designs

Two ways to join the incoming list to the customers on name. Design 1 uses `=`. Design 2 uses `IS NOT DISTINCT FROM`. The counts come from the cases `SG01-COUNT-EQ`, `SG01-COUNT-NDF` and `SG01-COUNT-NDF-FALSE`.

| | Design 1: `=` | Design 2: `IS NOT DISTINCT FROM` |
| --- | --- | --- |
| Pairs found | 32 | 41 |
| Pairs with a `NULL` name | 0 | 9 |
| False matches | 0 | 6 (the `NULL` pairs that name two different companies) |
| Missed matches | 3 (the three company rows) | 0 |
| Cost to run | one pass | one pass, and a join that a database may plan more slowly |
| Explain to a person | "same name, same row" | "two blanks count as the same", which sounds wrong until you say it with the company name |

A third design closes the gap: add `company_name` to the join. The case `SG01-COUNT-NDF-COMPANY` gives 27 pairs, with 3 `NULL`-name pairs, so the six false matches are gone. But look at the named pairs. Does 24 equal the 32 of design 1? What happened to the difference? (That is a preview of chapter 09: a field you add to the join can reject a match as well as confirm one.)

## Exercises

Run the cases in the container shell with `python3 exercises/run.py --guide 01`. With `--show` it prints each query and its rows. `ok` means the result agrees.

Run each query on the practice copy. Use `fuzzy-reset` between exercises if you edited a file.

### Exercise 1: Break the tie

Before you run it, **predict** which customers of Arizona (`AZ`) the query `SELECT id, state FROM crm.Customer ORDER BY state LIMIT 10` keeps, and whether you get the same ones on the next run. Then **change** the `ORDER BY` to `ORDER BY state, id` and **check** the result with the case `SG01-EX1-TIE`. The AZ rows are isolated in `SG01-EX1-AZ`. Builds on the chapter case `NB01-C005-FIX`. Which ids did you predict, and which are kept?

### Exercise 2: Edit a CSV

Customer 2 is "Foo, Inc.", a company with no last name. **Predict** how many pairs the name join of design 2 gives if customer 2 gets the last name `Foo`. Then **change** your copy of the data:

```sh
sed -i '/^2,/ s/^2,,,/2,,Foo,/' data/customers.csv
```

Reload the tables (the page [docker/README.md](../docker/README.md) shows how), run the join of design 2 again, and **check** it against `SG01-EX2-TOTAL`. The case `SG01-EX2-EDITED` does the same on a three-row file, `study-guides/cases/01/edited_customers.csv`, and counts only the pairs from those rows. This exercise makes a pair that passed before fail. Which pairs went away, and why those? Builds on `NB01-C061-FIX`. Run `fuzzy-reset` when you finish.

### Exercise 3: Add a column to the join

Design 3 adds `company_name` to the join. **Predict** which of the nine `NULL`-name pairs survive, by incoming row and customer `id`. Then **change** the join of design 2 and **check** your list with `SG01-EX3-PAIRS`. Builds on `NB01-C061-NULLS`.

### Exercise 4: Where does `NULL` sort?

**Predict** the first four `id` values of `SELECT id, last_name FROM crm.Customer ORDER BY last_name, id`. Then **change** the query to `ORDER BY last_name NULLS FIRST, id`, and **check** both with `SG01-EX4-DEFAULT` and `SG01-EX4-NULLS-FIRST`. A match that depends on which rows come first is not a match, it is luck. Builds on `NB01-C002-ORD`.

## Failure modes and boundaries

Each claim has a label and a case with the query as the evidence.

1. **SQL rule.** A `LIMIT` with no `ORDER BY` promises the count of rows and nothing else. Evidence: `SG01-FM-LIMIT-COUNT` (the count is always the same, and the chapter case `NB01-C002` shows the columns, never the rows).
2. **SQL rule.** An `ORDER BY` on a column with ties cuts the tied group at the `LIMIT`, and which rows it keeps is not defined. Evidence: `SG01-FM-TIE` counts the AZ rows kept against the AZ rows in the table.
3. **SQL rule.** `NULL = NULL` is not `TRUE`, so a join with `=` drops a pair of blanks. `IS NOT DISTINCT FROM` says `TRUE`. Evidence: `SG01-FM-NULL-EQ`.
4. **DuckDB rule.** `NULL` sorts last, ascending or descending, by default. SQL Server sorts it first. Check your own database before you rely on it. Evidence: `SG01-FM-NULL-ORDER`.
5. **This data.** Exactly three customers have no last name and no first name, and each has a company name. The incoming list has the same three. Evidence: `SG01-FM-THREE-NULLS`. The false matches of design 2 exist only because of this.
6. **DuckDB rule.** There is no `SET ANSI_NULLS`. The statement is a syntax error, and the lesson stays true: no setting turns two blanks into a match. Evidence: `SG01-FM-ANSI-NULLS`.

## Dialect notes

The SQL Server original wrote `TOP 10` where DuckDB writes `LIMIT 10`, and it sorted `NULL` first. DuckDB sorts it last, so an `ORDER BY` with `NULL`s in it can give a different first row in the two. If you want the same answer in both, say `NULLS FIRST` or `NULLS LAST` and do not trust the default. `IS NOT DISTINCT FROM` is standard SQL. SQL Server added it in version 2022. Before that, the habit was `a = b OR (a IS NULL AND b IS NULL)`. In another database, look for: the default `NULL` order, the spelling of the limit (`TOP`, `LIMIT`, `FETCH FIRST`), and whether `IS NOT DISTINCT FROM` exists.

## Connections

The `NULL` test comes back in guide 02, where each function has its own answer for a `NULL`. The name join comes back in guide 03, and the idea that a second field can confirm or reject a pair is the whole of guide 09. Guide 10 turns that into weights, and guide 12 puts the steps in one pipeline. There is no course lab for this chapter.

## Self-check

1. Trace: customer 3 and incoming row 3 are both "Snedley & Sons, L.L.C." and both have `NULL` names. Write the value after each step of the trace table for that pair, and the number of customers that the name-only join of design 2 returns for it.
2. Explain: why does a join with `=` return fewer pairs than design 2, and why is the larger number not simply better?
3. Transfer: a table of orders has a `coupon_code` that is `NULL` when no coupon was used. You join two such tables on `coupon_code` and the order id. What goes wrong with `=`, and what goes wrong if you switch to `IS NOT DISTINCT FROM`?
4. Evidence: what query would prove that a `LIMIT 5` over `ORDER BY state` is not repeatable, and what would you look at in the result?
