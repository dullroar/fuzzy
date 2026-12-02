# Study guide 09: Orthogonal Data

*Core question:* Which independent fields can confirm a match, and which can reject one?

Chapter: [Orthogonal Data](../09-Orthogonal-Data.ipynb) · Answers: [answers/09.md](answers/09.md)

## What this guide is for

When you finish this guide, you can do these things:

- Explain why one text field can hold two or three facts, and why each fact is a separate signal.
- Split such a field with `split_part` and say what the split throws away.
- Tell a field that confirms a match from a field that rejects one, and tell both from a field that says nothing.
- Predict what a missing value does to a rule that is built from several fields.
- Write the query that proves a claim about one signal.

Out of scope: the weights and the threshold of a score (chapter 10) and the measure of dirt (chapter 11). Here every signal votes once, and a vote is yes, no or silent.

## Before you begin

Start the container and restore the practice copy of the data. The steps are on the page [docker/README.md](../docker/README.md), and I will not repeat them here. Do that first and come back.

Write your prediction down before you run anything. A guess you make after you see the answer is not a guess. Keep your log in a file outside the repository.

The words of this chapter:

- **Orthogonal.** Independent. A field is orthogonal to the name when knowing the name tells you little about it.
- **Overloaded field.** One column that holds more than one fact, like `Snedley, Jr.` in a last name.
- **Confirm.** Both sides have the value, and the values agree.
- **Reject.** Both sides have the value, and the values disagree.
- **Silent.** One side has no value. The field neither confirms nor rejects.

## The matching problem

The chapter is about fields that carry more than they should: a "custom field" that holds a key, then a birth date, then a nickname, then an email behind a comma. The book calls the extra facts orthogonal, and it shows how to cut them out. This guide uses the cut for matching. After you cut, each piece is a separate signal, and an independent signal is what lets you say yes or no when the name alone can not.

The names are not enough here. Four customers are named Mortimer Snedley, or Mortimer Snedley, Jr., at the same street address. Take the customer with `id` 427 and the incoming row with `incoming_id` 10. The incoming last name is `Snedley, Jr.`, so the name field holds a name and a suffix. The ZIP code is `87740-0957`, so it holds a ZIP and four more digits. The first name agrees, and the street agrees. Is it the same person? The name can not say. The phone number, the email and the ZIP can.

## The rule to identify

The main technique is: cut the overloaded fields, then let each independent field vote, and reject the pair if any field rejects. Answer the five questions for it.

1. **What is compared?** The base last name and first name, to find the candidates. Then the ZIP, the first phone and the email, each against its own twin.
2. **What is normalized first?** The last name is cut at the comma, and the ZIP is cut at the hyphen. Both use `split_part`.
3. **What counts as equal?** The same text, character for character. A missing value on either side is not equal and is not different. It is silent.
4. **What information is thrown away?** The suffix, and the four digits after the hyphen. The cut keeps the base and drops the rest, unless you keep the rest as its own signal.
5. **Which mistake does the rule risk?** Both. A missed match, when dirt in one field (a typo, a missing area code) makes it reject a true pair. A false match, when every field is silent or shared, and nothing is left to reject.

Write your own answers in your log before you open the answer file.

## Trace one pair

The pair is customer `id` 427 and incoming `incoming_id` 10. Do the table by hand first. Cover the last column, fill it in on paper, and then uncover it. Each value has a case that proves it.

| Step | Value before | Function | Value after | Case |
| --- | --- | --- | --- | --- |
| 1 | incoming last name `Snedley, Jr.` | `split_part(..., ',', 1)`, then `=` against `Snedley` | `Snedley`, equal | SG09-TRACE-NAME |
| 2 | the same last name | `trim(split_part(..., ',', 2))` | `Jr.` | SG09-TRACE-SUFFIX |
| 3 | incoming ZIP `87740-0957` | `split_part(..., '-', 1)`, then `=` against the customer ZIP | `87740`, equal | SG09-TRACE-ZIP |
| 4 | the two emails | `=` | equal | SG09-TRACE-EMAIL |
| 5 | first phone `575-555-0956` and `575-555-0957` | `=` | not equal | SG09-TRACE-PHONE |
| 6 | the votes of steps 3 to 5 | count the yes and no votes, reject on any no | 2 confirm, 1 reject, `reject` | SG09-TRACE-DECISION |

Steps 1 and 2 are the cut, and step 2 shows what the cut would throw away: the customer has no suffix, so it says nothing about this pair. Steps 3 to 5 are the votes. Step 6 is the decision.

(Look at step 5 once more. The incoming row has the other phone number in its second phone field, and that one agrees. Why does the rule not use it? Your answer is a choice about which field is allowed to vote.)

## Compare the designs

There are four ways to decide, and they differ in how much the independent fields are allowed to do. Every design starts from the same candidates: first name equal, base last name equal on both sides. The counts are pairs of customer and incoming row, and the second number is how many incoming rows have at least one pair. Each comes from the case in the last column.

| Design | Pairs | Incoming rows | Case |
| --- | --- | --- | --- |
| Name only | 44 | 26 | SG09-COUNT-NAME |
| Name, and the ZIP must agree | 41 | 23 | SG09-COUNT-ZIP |
| Name, and no field may reject | 27 | 21 | SG09-COUNT-NOREJECT |
| Name, and all three fields must confirm | 20 | 18 | SG09-COUNT-ALLCONFIRM |

Now the questions of the template, in words:

- **Matches found.** Each design finds fewer pairs than the one before. That is the point, and also the risk.
- **False matches.** Name only is the loosest. Several customers share a name, an address and a phone, so a name hit is not yet a person. The "no field may reject" rule removes the pairs where a field disagrees, such as customer 427 against incoming row 10.
- **Missed matches.** The last design is the strictest, and it drops any pair where a field is silent, even when the other two agree. The failure modes show a rule that rejects a true pair because of one dirty field.
- **Cost to run.** Every design is one join and a few comparisons. The cut runs for each row, which is cheap here.
- **Easy to explain.** "The names agree, and nothing else disagrees" is a sentence a clerk can check. "All three confirm" is easier still, but it throws away good pairs.

## Exercises

Run the cases in the container shell with `python3 exercises/run.py --guide 09`. With `--show` it prints each query and its rows. `ok` means the result agrees. The file for the edit is in `study-guides/cases/09/`.

### Exercise 1: Who rejects?

Build on chapter case NB09-C031-B1, which cuts a field on a space. Incoming row 10 has four candidate customers (427, 428, 429, 430). Before you run it, **predict** for each one whether the first phone number agrees. Then **check** the four values in one result. Which of the four would you accept, and why? Case: SG09-EX1-REJECT.

### Exercise 2: Edit a CSV and break a match

Open `study-guides/cases/09/incoming_edit.csv`. It has three incoming rows, and row 10 has a first phone number that differs from the data. **Predict** which customers pass the "no field may reject" rule for row 10 in the original data, and which pass for the edited row. Then run both and **check** the lists. A match that passed before now fails, and others now pass. Make your own edit: change the email of row 10 to a different address and run the edited case again. Cases: SG09-EX2-BEFORE and SG09-EX2-AFTER, built on NB09-C031-B1.

### Exercise 3: The silent field

Build on chapter case NB09-C011-safe, where `try_cast` turns a bad key into `NULL`. Customer 429 has no email, and incoming row 7 has one. **Predict** the result of `C.email <> P.email` for this pair. Then **change** the test to `C.email IS DISTINCT FROM P.email` and **check** both. Which of the two would make customer 429 reject a true match? Case: SG09-EX3-NULL.

### Exercise 4: The space after the comma

Build on chapter case NB09-C026-split. **Predict** the length of the second piece when you cut `Snedley, Jr.` at the comma, and the length of the second piece of `Snedley`. Then **change** the query to wrap the piece in `trim` and **check** the lengths side by side. What would a join on the untrimmed piece do? Case: SG09-EX4-SUFFIX.

## Failure modes and boundaries

Each claim has a label and a case with the evidence.

1. **This data.** A missing value is common in the pairs. Evidence: SG09-FM-NULL counts the pairs where the email confirms, rejects and is silent. A rule that ignores the silent ones decides on less than it seems to.
2. **DuckDB rule.** `split_part` gives the empty text, not `NULL`, for a piece that does not exist. Two rows with no suffix then agree on the suffix. Evidence: SG09-FM-SPLIT. Check your own database, because a function that returns `NULL` here would make the suffix silent.
3. **SQL rule.** A join that compares an integer with text converts the text, and one bad key stops the whole query. Evidence: SG09-FM-CAST fails with a conversion error. The chapter shows the repair with `try_cast` in NB09-C011-safe.
4. **This data.** No ZIP code of the customer table has the four extra digits, and many incoming ZIP codes do. Evidence: SG09-FM-ZIP4. The extra digits can not confirm or reject anything here, because the other side is missing.
5. **This data.** A confirming field can be shared. Evidence: SG09-FM-SHARED counts the customers who share one first phone number. A phone that two people share confirms the household, and not the person.
6. **SQL rule.** A rejecting field can be dirt, not a different person. Evidence: SG09-FM-TYPO shows one pair with a phone number that has lost its area code, and another with a typo in the email. In both, the other two fields agree.

## Dialect notes

The SQL Server original used `CHARINDEX`, `PATINDEX`, `SUBSTRING` and `LEFT`/`RIGHT` arithmetic to cut a field, and the book says plainly that `split_part` would have been nicer. DuckDB has `split_part`, with a negative position that counts from the end, and `instr` for the position of a piece of text. A piece that does not exist is the empty text. It also has `try_cast`, as SQL Server does, and `IS DISTINCT FROM`, which treats `NULL` as a value. In another database, check what its cutting function returns for a missing piece, and what `=` gives when one side is `NULL`.

## Connections

The cut is the same idea as the parse of names in chapter 3 and the split of an email in chapter 5. The phone vote depends on the clean digits of chapter 6, and the dirt in the sixth failure mode is what chapter 11 measures. The weights that replace "any no rejects" are in [The Big Score](../10-The-Big-Score.ipynb), and the pipeline that puts the votes together is in [Tying It All Together](../12-Tying-It-All-Together.ipynb). The course lab for this chapter is [14a-Lab-Orthogonal-Data.sql](../Course/Lab-Files-For-Students/14a-Lab-Orthogonal-Data.sql).

## Self-check

1. Trace customer `id` 427 and incoming `incoming_id` 10 through the three independent fields. What does each one vote?
2. Explain why a field that is silent should not count as a reject, and why it should not count as a confirm.
3. A new file has the text `Garcia Lopez,Maria,02134-0001` in one field. The customer table has `02134` in its own ZIP column. Which cut gives the ZIP to compare, and which gives the one that is thrown away?
4. Which query would prove that a phone number is shared by customers who are not the same person? Write it, then compare it with the cases.
