# Study guide 08: Bad Characters

*Core question:* Which characters are in the field that you can not see?

Chapter: [Bad Characters](../08-Bad-Characters.ipynb) · Answers: [answers/08.md](answers/08.md)

## What this guide is for

When you finish this guide, you can do these things:

- Explain why two names that print the same can fail an `=` test.
- Find an invisible character by its length and its code point, not by its look.
- Trace one pair of rows through `length`, `unicode`, `trim` and `translate` by hand.
- Predict which characters `trim` removes and which it keeps.
- Write the query that proves a claim about a hidden character.

Out of scope: how to split a name (chapter 3) and how to score a near match (chapter 10). Here we only ask whether the text is what it looks like.

## Before you begin

Start the container and restore the practice copy of the data. The steps are on the page [docker/README.md](../docker/README.md), and I will not repeat them here. Do that first and come back.

Write your prediction down before you run anything. A guess you make after you see the answer is not a guess. Keep your log in a file outside the repository.

The words of this chapter:

- **Code point.** The number of a character. `unicode(c)` gives it and `chr(n)` makes the character back.
- **Space-like.** A character that prints as blank space but is not the plain space (code point 32).
- **Collation.** The rule that says which characters count as equal when you compare text.
- **Text NULL.** The four letters `NULL` in a file. It is a value, and it is not a missing value.
- **Round trip.** Turn a value into another type and back, then ask if you still have the same value.

## The matching problem

This chapter compares first names and last names, but the dirt is not in the spelling. The dirt is in the characters around the letters. A TAB in front of a name looks like nothing on the screen. A zero-width space inside a name looks like nothing at all. The match fails, and the person who reads the two rows swears that they agree.

The practice data is clean, so we make the dirt ourselves. Take the customer with `id` 427, Mortimer Snedley, and the edited incoming row with `incoming_id` 7. The edited file is `study-guides/cases/08/incoming_edit.csv`, and its row 7 has one TAB in front of `Mortimer`. Every other field of the two rows agrees. Only one character is different, and you can not see it.

(The import file of the chapter has a second kind of dirt: the text `NULL` where a value is missing. That one you can see, but it fools the database just as well.)

## The rule to identify

The main technique of this chapter is clean first, then compare: remove the hidden characters from both sides, then use `=`. Answer the five questions for it.

1. **What is compared?** The first name and the last name, after the cleaning.
2. **What is normalized first?** Every space-like character is changed to a plain space with `translate`. Then `trim` takes the plain spaces off both ends.
3. **What counts as equal?** The same characters, one for one. Case counts. Accents count. (Collation can change that, and the chapter has a section on it.)
4. **What information is thrown away?** The kind of white space that was there, and its place. If you go further and remove every space, you also throw away the gap between two words.
5. **Which mistake does the rule risk?** A missed match if a hidden character is not on your list. A false match if you strip so much that two different names become one.

Write your own answers in your log before you open the answer file.

## Trace one pair

The pair is customer `id` 427 and incoming `incoming_id` 7 of the edited file. Do the table by hand first. Cover the last column, fill it in on paper, and then uncover it. Each value has a case that proves it.

| Step | Value before | Function | Value after | Case |
| --- | --- | --- | --- | --- |
| 1 | `'Mortimer'` and `'` TAB `Mortimer'` | `=` | not equal | SG08-TRACE-EQ |
| 2 | the same two first names | `length` on both | 8 and 9 | SG08-TRACE-LEN |
| 3 | the same two first names | `unicode` on both | 77 and 9 | SG08-TRACE-CODE |
| 4 | the incoming first name | `trim` | length 9, still not equal | SG08-TRACE-TRIM |
| 5 | the incoming first name | `trim(translate(name, chr(9), ' '))` | `'Mortimer'`, length 8 | SG08-TRACE-FIX |
| 6 | the pair, with the cleaned first name and the last name | join | one pair | SG08-TRACE-DECISION |

Step 1 is the failure. Steps 2 and 3 are how you find the cause: the length is off by one, and the first code point is 9, not 77. Step 4 is the surprise of the chapter (the book says "Wha?"). Step 5 is the repair, and step 6 is the decision.

(Look at step 4 once more. `trim` is a function that removes white space, and a TAB is white space. Why did it keep the TAB? Your answer is the rule of this chapter.)

## Compare the designs

There are four ways to clean the incoming names before the join. The test input is five made-up incoming rows, and each one has a different hidden character: a zero-width space inside `Blanche`, a TAB, an em space and a no-break space in front of `Mortimer`, and one clean row for `Snedley, Jr.`. The counts are pairs against the customer table, and each comes from the case in the last column.

| Design | Pairs found | Case |
| --- | --- | --- |
| Plain `=` | 1 | SG08-COUNT-STRICT |
| `trim` on both sides | 7 | SG08-COUNT-TRIM |
| `translate` the 31 space-like characters, then `trim` | 10 | SG08-COUNT-TRANSLATE |
| `translate`, then remove every space | 11 | SG08-COUNT-SPACES |

Now the questions of the template, in words:

- **Matches found.** Each step finds more. The last design finds the pair that has a zero-width space inside the name, and the others can not.
- **False matches.** None in this test. But the last design is the loosest. The failure modes below show how it can join two names that are different.
- **Missed matches.** Plain `=` finds only the clean row. `trim` fixes the em space and the no-break space and misses the TAB. The 31-character list misses any character that is not on it.
- **Cost to run.** Every design is one join. The cleaning runs for each row, which is cheap at this size and a real cost at a million rows.
- **Easy to explain.** Plain and `trim` are easy. The list of 31 needs a sentence: "we change every kind of white space to a plain space first."

Notice that seven pairs and ten pairs are not seven and ten people. Several customers have the same name and address, as chapter 4 showed.

## Exercises

Run the cases in the container shell with `python3 exercises/run.py --guide 08`. With `--show` it prints each query and its rows. `ok` means the result agrees. The file for the edit is in `study-guides/cases/08/`.

### Exercise 1: Which characters does trim keep?

Build on chapter case NB08-C003. Before you run it, **predict** which of these six characters `trim` removes from the front of `Mortimer`: line feed, next line (133), ideographic space, narrow no-break space, word joiner and the byte order mark. Then **change** nothing and **check** the length before and after for each. (The chapter's list has 31 code points. Is `trim` closer to all of them or to half?) Case: SG08-EX1-KINDS.

### Exercise 2: Edit a CSV and watch the count move

Open `study-guides/cases/08/incoming_edit.csv`. It has three incoming rows, and row 7 has a TAB. **Predict** how many pairs a plain name join finds against the customer table, and how many it finds if you clean the first name with `trim(translate(first_name, chr(9), ' '))`. Then run both and **check** the counts. Now make your own edit: put a TAB in front of `Blanche` in row 6 and run the plain join again. Does the count go down by the number that you expected? Cases: SG08-EX2-STRICT and SG08-EX2-FIX, built on NB08-C006.

### Exercise 3: The curly apostrophe

Build on chapter case NB08-C022. The text `O'Connor` can come in with a straight apostrophe, or with a curly one (code point 8217). **Predict** whether `NOACCENT` and `NOCASE` make the two spellings equal. Then **change** the query to replace the curly one with the straight one, and **check** all four comparisons in one row. Case: SG08-EX3-APOS.

### Exercise 4: The leading zero

Build on chapter case NB08-C001-F1. The ZIP code of Brideau in the import file starts with a zero. **Predict** whether the first five characters still match after you turn them into a number and back into text. **Check** the three values side by side. What would your join do with a ZIP column that an import tool had typed as a number? Case: SG08-EX4-ZERO.

### Exercise 5: Four letters that are not a missing value

Build on chapter case NB08-C001-B1. The import file writes a missing value as the letters `NULL`. **Predict** how many rows have a real `NULL` in `PostalCode` when you read the file as text, and how many have the text. Then **change** the read to say `nullstr = 'NULL'` and **check** the counts again. Case: SG08-EX5-NULLSTR.

## Failure modes and boundaries

Each claim has a label and a case with the evidence.

1. **DuckDB rule.** `trim` removes only some of the 31 space-like characters. Evidence: SG08-FM-TRIM counts how many of the 31 vanish when you trim each one alone. Check your own database, because the list differs from one product to the next.
2. **SQL rule.** The text `NULL` is not a `NULL`. Evidence: SG08-FM-NULLTEXT counts real nulls and text in the import file. A join on a real `NULL` never matches, and a join on the text matches the text.
3. **DuckDB rule.** The default collation is binary, so `'Snedley' = 'SNEDLEY'` is false. `NOCASE` repairs the case, and it does not repair an accent. Evidence: SG08-FM-COLLATION.
4. **DuckDB rule.** Two columns with different collations can not be compared without a `COLLATE` on one side. Evidence: SG08-FM-CLASH, which fails with a collation error. The chapter shows the fix in NB08-C040.
5. **SQL rule.** Removing every space can join names that are different. Evidence: SG08-FM-SPACES shows `Garcia Lopez` joining a spelling that is not the same name.
6. **This data.** The import file has no odd characters at all. Evidence: SG08-FM-CLEAN counts the rows that hold anything outside printable ASCII. The hidden characters of this guide are made with `chr()`, because the file does not punish you for them.

## Dialect notes

The SQL Server original used `LTRIM`, `RTRIM` and `NCHAR`, and its `TRIM` did not remove a TAB or an em space. DuckDB has `trim`, `translate`, `chr` and `unicode`. Its `trim` removes the no-break space and the em space, and it keeps the TAB, the zero-width space and the byte order mark. The chapter writes the list of 31 code points with a small macro, `space_like()`, because DuckDB has no built-in for it. In another database, look at what its trim function removes before you trust it, and look at the default collation of the column.

## Connections

Clean, then compare: this rule is behind names (chapter 3), phone numbers (chapter 6) and dates (chapter 7). The leading zero of a ZIP code came up in chapter 4. A hidden character is the reason that chapter 11 counts the dirt before it matches. Read [Data Quality, or GIGO](../11-Data-Quality-Or-GIGO.ipynb) when you want to see how to measure it.

## Self-check

1. Trace customer `id` 427 and the edited `incoming_id` 7 through `length` and `unicode`. What are the four values?
2. Explain why `trim` leaves a TAB at the front of a name.
3. A new file has the name `Mary` followed by a no-break space, and a clean `Mary` in your table. Does `trim` repair it, and does the 31-character list?
4. Which query would prove that a name holds a zero-width space? Write it, then compare it with the cases.
