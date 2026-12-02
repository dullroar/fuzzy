# Study guide 07: Dates, Dates, Dates

*Core question:* Which date did the text mean?

Chapter: [Dates, Dates, Dates](../07-Dates-Dates-Dates.ipynb) · Answers: [answers/07.md](answers/07.md)

## What this guide is for

When you finish this guide, you can do these things:

- Explain why two values that show the same day can still fail an equality test.
- Say which format a piece of date text needs before you can read it, and what happens when the text does not fit.
- Trace one pair of date values through a parse, a cut to a day and a decision, by hand.
- Predict when a two-digit year lands in the wrong century, and when a day and a month swap places.
- Write the query that proves a claim about a date rule.

Out of scope: time zones, and the date and time functions that are not in the chapter. Here we only ask whether two dates are the same day.

## Before you begin

Start the container and restore the practice copy of the data. The steps are on the page [docker/README.md](../docker/README.md), and I will not repeat them here. Do that first and come back.

Write your prediction down before you run anything. A guess you make after you see the answer is not a guess. Keep your log in a file outside the repository.

The words of this chapter:

- **Timestamp.** A date plus a time of day, down to a fraction of a second.
- **Parse.** Read text and turn it into a date, using a format you name.
- **Format.** The pattern of the text, such as `%B %d, %Y` for `April 1, 1990`.
- **Pivot.** The two-digit year where the century changes from one to the next.
- **NULL.** The answer `try_strptime` gives when the text does not fit the format.

## The matching problem

This chapter compares one thing: a date of birth. The customer side keeps it as a timestamp, with a time of day that nobody cares about. The incoming side keeps it as text, and the text comes in more than one style. Our data files have no date column, so this guide uses a small synthetic file, `study-guides/cases/07/date_pairs.csv`. Each row has an `id`, the customer value and the incoming text.

Take the row with `id` 1. The customer value is `1990-04-01 12:53:49`, and the incoming text is `April 1, 1990`. A person sees the same birthday in a second. The database sees a timestamp with a lunch-time clock on it, and a string of letters.

The dirt here is not a typo, with one exception: the row with `id` 2 says `Aprool`. The rest is a difference of style, and a difference of precision. Row 3 is `19900401`, row 4 is `04/01/90`, and row 5 is already ISO. Row 6 is a real mismatch, April 2, so the rule must be able to say no.

## The rule to identify

The main technique of this chapter is: parse the text with an explicit format, cut both sides to a day, and then compare. Answer the five questions for it.

1. **What is compared?** Two calendar days, one from each side.
2. **What is normalized first?** The incoming text is parsed with a format you name. The customer timestamp is cast to a date. Both end as the same type.
3. **What counts as equal?** Year, month and day are all equal. The time of day does not count, because the cut removed it.
4. **What information is thrown away?** The time of day, and the style of the text. A two-digit year also loses its century, and the parser puts it back by a rule.
5. **Which mistake does the rule risk?** A missed match when the text fits no format on your list. A false match when a format reads the text the wrong way, for example day and month swapped, or a year in the wrong century.

Write your own answers in your log before you open the answer file.

## Trace one pair

The pair is row `id` 1 of `date_pairs.csv`. Do the table by hand first. Cover the last column, fill it in on paper, and then uncover it. Each value has a case that proves it.

| Step | Value before | Function | Value after | Case |
| --- | --- | --- | --- | --- |
| 1 | `1990-04-01 12:53:49` and `April 1, 1990` | `=` | not equal | SG07-TRACE-RAW |
| 2 | `April 1, 1990` | `try_strptime(text, '%B %d, %Y')` | `1990-04-01 00:00:00` | SG07-TRACE-PARSE |
| 3 | the customer timestamp and the parsed timestamp | `=` | not equal | SG07-TRACE-TIME |
| 4 | both values | `CAST(... AS DATE)` | `1990-04-01` and `1990-04-01` | SG07-TRACE-DATE |
| 5 | the pair, with the parse test | `CASE` | `Match!` | SG07-TRACE-DECISION |

Step 1 is the failure that starts the chapter. Step 2 turns the text into a value of the right type. Step 3 is the trap, and I like it because it looks so reasonable: the day is right, and the match still fails. Step 4 is the repair. Step 5 is the decision.

(Look at step 3 once more. The parsed value has a time of `00:00:00`. Which side has a different time, and who put it there?)

## Compare the designs

There are three ways to match the date. The first compares the whole timestamp with a date that you parse from ISO text. The second casts both to a date and reads one format. The third casts both to a date and tries four formats in turn. The counts are for the six rows of `date_pairs.csv`, and they come from the cases named in the last column.

| Design | Matches found | False matches | Unreadable texts | Cases |
| --- | --- | --- | --- | --- |
| Whole timestamp against the parsed ISO date | 0 | 0 | not counted | SG07-COUNT-WHOLE |
| Cast to a date, one format (`%B %d, %Y`) | 1 | 0 | not counted | SG07-COUNT-ONE |
| Cast to a date, four formats in turn | 4 | 0 | 1 | SG07-COUNT-ANY, SG07-COUNT-FALSE, SG07-COUNT-INVALID |

Now the questions of the template, in words:

- **Matches found.** The whole timestamp finds nothing, and the four formats find the most.
- **False matches.** None here. Rows 2 and 6 are the ones that must not match, and they do not. That is a property of these six rows, so do not trust it on a bigger file.
- **Missed matches.** The one-format design misses every text that is not in that style. The four-format design misses what is not on its list. Row 2 is such a case, and here the miss is right, because `Aprool` is not a date.
- **Cost to run.** All three are one pass over the rows. The four-format design tries up to four parses for each row, which is cheap at this size.
- **Easy to explain.** The one-format design is easy: "same day, in this style." The four-format design needs a list that a person can read and check.

## Exercises

Run the cases in the container shell with `python3 exercises/run.py --guide 07`. With `--show` it prints each query and its rows. `ok` means the result agrees. The files for the edits are in `study-guides/cases/07/`.

### Exercise 1: The clock on the timestamp

Build on chapter case NB07-C002-time. Before you run it, **predict** what the whole-timestamp test says when the customer time is exactly midnight, and what it says one second later. Then **change** the time of day in the customer value and **check** both results. Why does a database that stores a date as midnight hide this trap? Case: SG07-EX1-MIDNIGHT.

### Exercise 2: Edit a CSV, then break a match

Open the edited copy `study-guides/cases/07/date_pairs_edit.csv`. Two rows differ from the original. Row 2 now says `April 1, 1990`, and row 4 now says `01/04/90`. **Predict** whether row 2 matches now, and whether row 4 still matches when you read it as month, day, year. Then read the edited file in place of the original and **check** both counts. (Then read row 4 as day, month, year, and see what you get.) Cases: SG07-EX2-FIXED, SG07-EX2-SWAP and SG07-EX2-SWAPREAD, built on NB07-C019 and NB07-C034-order.

### Exercise 3: The century

Row 6 of the edited file says `04/01/40`. Build on chapter case NB07-C028. **Predict** which year the `%m/%d/%y` format gives it. Then **check** it. The customer was born in 1990, so also write the repair that moves a date back 100 years when it lies after the reference date, and check what it gives. Cases: SG07-EX3-PIVOT and SG07-EX3-SHIFT, built on NB07-C028 and NB07-C031.

### Exercise 4: How old is old enough

Build on chapter case NB07-C025-boundary. A person was born on 1990-12-31, and today is 2023-07-27. **Predict** the age that `date_diff('year', ...)` gives, and the age that `date_sub('year', ...)` gives. Then **check** both. Which one would you use to test for eighteen? Case: SG07-EX4-AGE.

## Failure modes and boundaries

Each claim has a label and a case with the evidence.

1. **SQL rule.** A comparison with NULL is NULL, not false, and a `CASE` takes the `ELSE` branch. A test for "different" on unreadable text also fails to fire. Evidence: SG07-FM-NULL gives `No Match!` for the equal test and `Not Different!` for the unequal test.
2. **DuckDB rule.** `CAST` reads only ISO text. `CAST('April 1, 1990' AS DATE)` stops with an error, where SQL Server read it. Evidence: SG07-FM-CAST. Check your own database, because the default differs.
3. **DuckDB rule.** The `%y` format reads 00 to 68 as 20xx and 69 to 99 as 19xx. Evidence: SG07-FM-PIVOT gives 2068 and 1969. SQL Server pivots at 49, so the same text can give a different century.
4. **SQL rule.** A year difference counts calendar-year boundaries, not full years. Evidence: SG07-FM-BOUNDARY gives 18 and 17 for a birth on 2005-12-31.
5. **SQL rule.** Day-first and month-first text can both be valid dates, so the text alone does not tell them apart. Evidence: SG07-FM-ORDER shows that `01/04/90` and `04/01/90` read as the same day under opposite formats, and both parse.
6. **This data.** Only one incoming text fits none of the four formats: the row with `id` 2. Evidence: SG07-FM-INVALID. A different file would fail in other places.

## Dialect notes

The SQL Server original used `CAST` and `CONVERT` to read text, `ISDATE` to test it, `DATEDIFF` to count years and a two-digit-year window with a pivot of 49. DuckDB reads text with `strptime` and an explicit format, and `try_strptime` gives NULL instead of an error, which takes the place of `ISDATE`. Its pivot is 69. Its `date_diff` counts boundaries as `DATEDIFF` did, and `date_sub` counts full years. In another database, look for the way to name a format, the way to get NULL instead of an error, and the two-digit-year rule, in that order.

## Connections

Parse, cut, then compare: you will use that order again for names (chapter 3), addresses (chapter 4) and phone numbers (chapter 6). A date of birth is also the independent field that chapter 9 uses to confirm or reject a name match, and chapter 11 counts the unreadable values before you match. Read [Orthogonal Data](../09-Orthogonal-Data.ipynb) when you want to see a date of birth do that work.

## Self-check

1. Trace row `id` 5 of `date_pairs.csv` through the four-format design. Which format reads it, and what are the two dates that meet at the comparison?
2. Explain why the whole-timestamp test finds no match, even though the day is the same.
3. A new file has the text `03/04/05` in one row and `2005-04-03` in another. Which readings of the first text are possible, and how would you decide?
4. Which query would prove that a text fits none of your formats? Write it, then compare it with the cases.
