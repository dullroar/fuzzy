# Study guide 06: Phone Numbers

*Core question:* What is left of a phone number when you keep only the digits?

Chapter: [Phone Numbers](../06-Phone-Numbers.ipynb) · Answers: [answers/06.md](answers/06.md)

## What this guide is for

When you finish this guide, you can do these things:

- Say what a "digits only" phone number keeps, and what it throws away.
- Explain why two phone numbers that a person reads as one number can still fail an equality test.
- Trace one pair of rows from raw text to digits to a seven-digit ending, and say why the last step is a gamble.
- Predict when a cut, a prefix or an ending joins two numbers that belong to different people.
- Write the query that proves a claim about a phone rule.

Out of scope: email (chapter 5), bad characters in general (chapter 8) and scoring (chapter 10). Here we only look at the digits.

## Before you begin

Start the container and restore the practice copy of the data. The steps are on the page [docker/README.md](../docker/README.md), and I will not repeat them here. Do that first and come back.

Write your prediction down before you run anything. A guess you make after you see the answer is not a guess. Keep your log in a file outside the repository.

The words of this chapter:

- **Digits only.** The phone text after every space, bracket, dash and letter is gone.
- **Ending.** The last seven digits, cut with `right(digits, 7)`. It has no area code.
- **Country code.** A leading `1` (in the United States) that is not part of the ten-digit number.
- **Extension.** The digits after `Ext.` or after a comma. They name a desk, not a phone.
- **Heuristic.** A rule that is right most of the time, and that you must be able to break on purpose.

## The matching problem

This chapter compares phone numbers, and a person has two slots for them: `phone1` and `phone2`. People type phone numbers in any shape they like. Brackets, dashes, dots, a `+1`, an extension, and (my favorite) a note such as `Aunt Judy's #`. The chapter spends its time on that dirt, and you should read it.

Here is a surprise about our data, though. Every phone in the customer table and in the incoming table already has the shape `999-999-9999`, or the short shape `999-9999`. The dirt in our rows is not punctuation. It is a **missing area code**.

Take the customer with `id` 178 and the incoming row with `incoming_id` 17. Both are Charlene Hamilton. The customer has `707-555-1771`. The incoming row has `555-1771`. A person reads one number with a piece missing. The `=` operator reads two different strings.

## The rule to identify

The main technique of this chapter is "keep only the digits, then compare." Answer the five questions for it.

1. **What is compared?** The digits of a phone text, from either slot of one table against either slot of the other.
2. **What is normalized first?** Every character that is not a digit is replaced and removed: spaces, brackets, dashes, dots, commas, `+`, `#` and the letters. The text goes through `upper()` first, because DuckDB `translate()` is case-sensitive.
3. **What counts as equal?** The two digit strings are the same, character for character. Length counts, so a number with an area code and a number without one are not equal.
4. **What information is thrown away?** The shape (brackets and dashes), the words (`Ext.`, `Aunt Judy's`), and if you cut to ten digits, every digit after the tenth. An extension can leave with them. Or it can stay, and then it breaks the match.
5. **Which mistake does the rule risk?** The digits-only rule risks a missed match: a `+1` or an extension adds digits, so equal phones look unequal. The seven-digit ending rule risks a false match: it ignores the area code, so two phones in two cities can look equal.

Write your own answers in your log before you open the answer file.

## Trace one pair

The pair is customer `id` 178 and incoming `incoming_id` 17, on `phone1`. Do the table by hand first. Cover the last column, fill it in on paper, and then uncover it. Each value has a case that proves it.

| Step | Value before | Function | Value after | Case |
| --- | --- | --- | --- | --- |
| 1 | `707-555-1771` and `555-1771` | `=` | not equal | SG06-TRACE-RAW |
| 2 | the same two texts | `digits()` (upper, translate, replace) on both | `7075551771` and `5551771`, still not equal | SG06-TRACE-DIGITS |
| 3 | the two digit strings | `length()` | 10 and 7 | SG06-TRACE-LEN |
| 4 | the two digit strings | `right(digits, 7)` on both | `5551771` and `5551771`, equal | SG06-TRACE-RIGHT7 |
| 5 | the pair, the ending and the last name | join | one pair | SG06-TRACE-DECISION |

Step 2 is where many readers expect a match, and there is none. Cleaning does not add the missing three digits. Step 4 is the repair by cutting, and step 5 is the decision: the endings agree and the last names agree, so the pair is a match.

(Look at step 4 once more. It makes the pair match by ignoring the area code. Is the area code noise, or is it the part that tells two people apart? That is the whole trick, and the whole risk.)

`digits()` is a small macro of this guide. It is the chapter's `translate` and `replace` pair with `upper()` in front, written once so the queries stay short.

## Compare the designs

There are three ways to match a phone. The first is strict equality on the raw text. The second is equality on the digits only. The third is equality on the seven-digit ending. All three compare each phone slot of a customer with each phone slot of an incoming row, and a pair counts once. The counts come from the cases in the last column.

| Design | All pairs | Pairs with the same last name | Cases |
| --- | --- | --- | --- |
| Strict `=` on the raw text | 71 | 39 | SG06-COUNT-STRICT, SG06-COUNT-STRICT-NAME |
| Digits only, then `=` | 71 | 39 | SG06-COUNT-DIGITS, SG06-COUNT-DIGITS-NAME |
| Last seven digits | 74 | 41 | SG06-COUNT-RIGHT7, SG06-COUNT-RIGHT7-NAME |

Read the columns like this. "All pairs" uses the phone alone. "Pairs with the same last name" adds the last name as a second, independent field, which chapter 9 explains.

The first two rows are the same number, and that is not a mistake. Our data has no punctuation to remove (see the last claim in the next section), so the cleanup has nothing to do here. In your own data it would. The third row finds three more pairs. Which three? SG06-COUNT-EXTRA lists them: two of them are the same person and one is not.

Now the questions of the template, in words:

- **Matches found.** The ending finds the most.
- **False matches.** The ending has all of them. One of its three extra pairs joins two different last names.
- **Missed matches.** Strict and digits-only miss any number with a missing area code, a `+1` or an extension. The ending misses a number with a typo in the last seven digits.
- **Cost to run.** All three are one join. The digits and the ending run a function on each row, so they cost more, but not enough to matter at this size.
- **Easy to explain.** Strict is the easiest: "same text." Digits-only is easy: "same digits." The ending is the hardest: "same, if we ignore the city."

## Exercises

Run the cases in the container shell with `python3 exercises/run.py --guide 06`. With `--show` it prints each query and its rows. `ok` means the result agrees. The file for the edits is `study-guides/cases/06/phone_edit.csv`.

### Exercise 1: A country code breaks a match

Build on chapter case NB06-C008. Open the small file `study-guides/cases/06/phone_edit.csv`. Its row 901 is Charlene Hamilton again, and her `phone1` is now `+1 (707) 555-1771`. Before you run it, **predict** whether the digits-only join still finds customer 178. Then **change** nothing in the query, read the edited file in place of the incoming table, and **check** the pair count. After that, add the chapter's leading-1 rule (watch the length test: for an eleven-digit string it must say more than 10) and check again. Cases: SG06-EX1-PLUS1 and SG06-EX1-FIX.

### Exercise 2: Make a false match pass

Build on chapter case NB06-C014-suffix. Customer 33 and incoming row 19 have different last names and different area codes (`914` against `508`) but one shared ending in `phone2`. **Predict** what the seven-digit ending does with them. Then **change** the join to compare the full digits and see what happens to the pair. (Two people in two cities, and one number. Which one would you call?) Cases: SG06-EX2-FALSE and SG06-EX2-AREA.

### Exercise 3: An extension hides a number

Build on chapter case NB06-C002. Row 902 of the same file has `(707) 555-1771 Ext. 12`. **Predict** the digit string of that row, and whether it equals customer 178's digits. Then **change** the comparison to `left(digits, 10)` and **check** both results. Last, pull the extension out with the chapter's regular expression, so you keep it instead of throwing it away. Cases: SG06-EX3-EQUAL, SG06-EX3-LEFT10 and SG06-EX3-EXT.

### Exercise 4: The leading zero

Build on chapter case NB06-C002-zero. The text `0121 496 0123` has a leading zero. **Predict** whether the text, with the spaces removed, equals the same value after it becomes a number and returns to text. Then **check** it. If your phone column were a number from the start, what would you lose? Case: SG06-EX4-ZERO.

## Failure modes and boundaries

Each claim has a label and a case with the evidence.

1. **SQL rule.** A match on the last four digits of an identifier joins different identifiers. Evidence: SG06-FM-LAST4 shows `123-45-5555` matching `***-**-5555`, and `555-55-5556` not matching.
2. **DuckDB rule.** `translate()` is case-sensitive, so the lowercase letters of `Ext.` stay in the text unless you call `upper()` first. Evidence: SG06-FM-CASE gives `8005551234xt67` and `800555123467`. Check your own database, because the SQL Server original ignored case.
3. **This data.** An ending of seven digits is shared by phones with two or more area codes. Evidence: SG06-FM-SUFFIX counts 11 such endings in `phone2` of the customers. Another file would give another count.
4. **SQL rule.** The test "starts with 1 and is longer than 9" is a heuristic. A ten-digit number that starts with `1` loses its first digit. Evidence: SG06-FM-TEN shows `1235551234` becoming nine digits.
5. **This data.** No phone in these tables changes when the dashes go, so cleanup alone cannot repair a match here. Evidence: SG06-FM-CLEAN counts 0 phones whose digits differ from the text with the dashes removed.

## Dialect notes

The SQL Server original used `TRANSLATE` with a list of impossible characters, and a case-insensitive collation made `Ext.` vanish. DuckDB has `translate()`, but it is case-sensitive, so this edition calls `upper()` first and adds the letters `A` to `Z` to the list. DuckDB `translate()` also needs the same number of characters on both sides, so the chapter builds the replacement list with carets, and `digits()` does it with `repeat('^', 34)`. In another database, look for the collation first and for the length rule of `TRANSLATE` second. Postgres and Oracle have `translate()`. For anything bigger, `regexp_replace(x, '[^0-9]', '', 'g')` is the usual choice.

## Connections

Clean, then compare, in that order: you will use it again for names (chapter 3), addresses (chapter 4) and dates (chapter 7). The false-match risk of the ending is the reason chapter 9 asks for a second, independent field, and chapter 10 turns the "close enough" rule into a score. Read [Orthogonal Data](../09-Orthogonal-Data.ipynb) when you want to see how a last name rescues a weak phone match.

## Self-check

1. Trace the pair `id` 178 and `incoming_id` 17 on `phone1`. What are the two digit strings, and what are the two endings?
2. Explain why digits-only cleanup does not join a number with an area code to the same number without one.
3. A new file has the phones `(212) 555-0147` in one row and `+1 212 555 0147 x9` in another. Does a digits-only join find them, and what would you change?
4. Which query would prove that the ending rule joins phones from two different area codes? Write it, then compare it with the cases.
