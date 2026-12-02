# Study guide 01: A SELECT Review

*Core question:* What does a query promise about rows and their order, and what does it leave to chance?

Chapter: [A SELECT Review](../01-A-SELECT-Review.ipynb) · Answers: [answers/01.md](answers/01.md)

## What this guide is for

This is a small fixture guide. It is real enough to pass every rule of the checker, and no reader ever sees it. When you finish it, you can do these things:

- Explain why a query without `ORDER BY` promises no order at all.
- Say which rows a `GROUP BY` keeps and which it folds together.
- Trace one pair of rows through a cleanup step by hand.
- Predict a row count before you run the query, and then check it.

Out of scope: window functions and anything about performance. Those come later.

## Before you begin

Start the container and restore the practice copy of the data. The steps are on the page [docker/README.md](../docker/README.md), and I will not repeat them here. Do that first, and come back.

One rule matters more than the others: write your prediction down before you run anything. A guess you make after you see the answer is not a guess. Keep the log in a file of your own, outside the repository.

The words of this chapter:

- **Row.** One record of a table.
- **Group.** The rows that share the same value in the grouping column.
- **Tie.** Two rows that the sort key can not tell apart.
- **Promise.** What the language guarantees, in any standard database.

## The matching problem

Before you can match two rows, you need to know that you are looking at the rows you think you are. This chapter compares nothing yet. It looks at the one field that every later chapter depends on: the state column of the customer table, which holds the same state in more than one spelling.

Look at the customers with `id` 1001 and `id` 1002. One has the state `TX` and the other has `Tx`. A person reads both as Texas. A `GROUP BY` that compares the raw text reads them as two states, and so the count for Texas comes out too low.

That is a missed match, and it is the plainest one in the book. It costs nothing to find if you look, and it hides in a report if you do not look. Notice that nothing failed. No error, no warning, and a number that looks fine.

## The rule to identify

The main technique of this chapter is the grouped count. Answer the five questions for it.

1. **What is compared?** The state column of each row, as text.
2. **What is normalized first?** Nothing, in the plain version. In the repaired version, `upper()` is applied to the text before the grouping.
3. **What counts as equal?** Two values are equal when every character is equal, so `TX` and `Tx` are different values until a function changes one of them.
4. **What information is thrown away?** The grouping throws away which row said which spelling. After `upper()`, the original case is gone.
5. **Which mistake does the rule risk?** A missed match in the plain version. A false match is possible only when two different codes become the same after the cleanup, and for state codes that does not happen.

Write your own answers in your log before you open the answer file for the chapter.

## Trace one pair

The pair is `id` 1001 and `id` 1002. Do the table by hand first. Cover the last column, fill it in on paper, and then uncover it.

| Step | Value before | Function | Value after |
| --- | --- | --- | --- |
| 1 | `TX` (id 1001) | `upper` | `TX` |
| 2 | `Tx` (id 1002) | `upper` | `TX` |
| 3 | `TX` and `TX` | `=` | equal |
| 4 | the pair | `GROUP BY` | one group of two rows |

The case `SG01-TRACE-STATE` shows the values of steps 1 and 2. The case `SG01-TRACE-GROUP` shows the group of step 4. The decision in the last row is a match, and the evidence for it is the count of two.

## Compare the designs

Two designs give the count for Texas. The strict design groups the raw text. The cleaned design groups `upper(State)`.

| Design | Matches found | False matches | Missed matches | Cost to run | Explain to a person |
| --- | --- | --- | --- | --- | --- |
| Strict | 1 group of one row for each spelling | 0 | 1 | one pass | easy, but the answer is wrong |
| Cleaned | 1 group of two rows | 0 | 0 | one pass and one function call for each row | easy: "I made the case the same" |

The counts come from `SG01-COUNT-STRICT` and `SG01-COUNT-CLEAN`. Both cases run on the practice copy, so your numbers match if you restored it.

The cost column deserves a word. On a table this small it is a rounding error. I mention it because the habit of writing the cost down is worth having when the table has ten million rows and the function is not so cheap.

## Exercises

### Exercise 1: Break the tie

**Predict** the first three rows of the customer table when you sort only by state. Then **change** the query to sort by state and `id`, and check what moves. The case is `SG01-TIE-ORDER`, and it builds on the chapter case for `ORDER BY`. Which rows did not move, and why?

### Exercise 2: Edit the CSV

Open your copy of the customer CSV and change the state of `id` 1002 from `Tx` to `TX`. **Predict** the strict count before you run it. The case `SG01-CSV-EDIT` holds the result after the change. The strict design and the cleaned design should now agree. Why do they?

### Exercise 3: Make a match fail

Change the cleaned design so that it groups on `lower(State)` for one half of the data and on `upper(State)` for the other half. **Predict** which pair now fails to match. The case `SG01-SPLIT-CASE` holds the result. What does this tell you about where a cleanup function must be applied?

## Failure modes and boundaries

- **SQL rule.** A query with no `ORDER BY` promises no order. The evidence is `SG01-NO-ORDER`, which runs the same query twice with a changed row layout and compares the sets, not the order.
- **SQL rule.** `GROUP BY` compares the exact values. Evidence: `SG01-COUNT-STRICT`.
- **DuckDB rule.** String comparison is case sensitive in the default setting. Check your own database, because some products compare without case by default. Evidence: `SG01-TRACE-STATE`.
- **This data.** Only one state has two spellings. Evidence: `SG01-COUNT-CLEAN` against `SG01-COUNT-STRICT`.

## Dialect notes

The SQL Server original sorted and compared without case in its default collation, so the `Tx` problem did not show there. DuckDB compares exactly. In another database, look for the collation or the case setting of the column before you trust a count. Only `upper()` and `lower()` matter in this chapter, and both exist in every product I know.

## Connections

Chapter 02 builds the whole set of cleanup functions that this guide used once. Chapter 08 is about the characters that you can not see, and a space after `TX` is exactly that kind of dirt. The guide for chapter 02 uses the same two customers again. The course lab for this chapter is the first lab of the course.

## Self-check

1. Trace the pair `id` 1001 and `id` 1002 through `upper()` and the grouping. What is the value after each step?
2. Explain why a missing `ORDER BY` is not a bug in the database.
3. A table of product codes has `ab-1` and `AB-1`. Which design from this guide do you use, and what mistake do you risk?
4. What query would prove that no two different state codes became equal after `upper()`?
