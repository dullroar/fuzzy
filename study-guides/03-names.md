# Study guide 03: Names, Names, Names

*Core question:* When are two names the same person?

Chapter: [Names, Names, Names](../03-Names-Names-Names.ipynb) · Answers: [answers/03.md](answers/03.md)

## What this guide is for

Chapter 03 gives you three tools for names: cut a last name down to its first word, strip the punctuation, and compare the sound with `SOUNDEX`. This guide makes you use them on one pair of rows until you can say what each tool keeps and what it throws away. When you finish, you can do these things:

- Trace a last name through the cut, the translate and the replace, and say the value after each step.
- Explain why two names that match after cleanup are still not proof of one person.
- Predict which of two designs, strict or normalized, finds a pair, and by how many.
- Break a match by changing one character of the rule or one value of the data, and then repair it.
- Name the claim behind a result as a SQL rule, a DuckDB rule or a fact about this data.

Out of scope: first names and nicknames, business names and the other lessons of the chapter's second half. They are in the chapter, and they use the same habits.

## Before you begin

Start the container and restore the practice copy of the data. The steps are on the page [docker/README.md](../docker/README.md), and I will not repeat them here. Do that first, and come back.

One habit matters more than the others: write your prediction down before you run anything. A guess that you make after you see the answer is not a guess. Keep the log in a file of your own, outside the repository.

The words of this chapter:

- **Normalize.** Change a value to a standard shape before you compare it.
- **Key.** The normalized value that two rows must share to count as a match.
- **Suffix.** The `Jr.` or `III` that follows a last name.
- **Soundex.** A four-character code that is the same for names that sound alike.
- **Pair.** Two different rows that you compare. The pair `a`, `b` and the pair `b`, `a` are one pair.

## The matching problem

This chapter compares the last name, and in a few places the first name. The dirt is the kind that people make: a comma, a suffix, a period, a hyphen where another row has a space.

Look at the customers with `id` 427 and `id` 430. Both are Mortimer. Row 427 has the last name `Snedley`, and row 430 has `Snedley, Jr.`, with the comma, the space and the period. They live at the same address in Raton. A person reads these as a father and a son, or as one man who sometimes writes his suffix. The `=` operator reads them as two different strings, so a plain join on `last_name` never pairs them.

That is a missed match. It is the cheap kind to fix, and you fix it in the first half of this chapter. The second question is harder, and I will ask it at the end of the trace: once the names are equal, do you have the same person?

## The rule to identify

The main technique is the normalized last name: cut at the first space, change the punctuation to spaces, and take the spaces out. Answer the five questions for it.

1. **What is compared?** The `last_name` of each row, as text.
2. **What is normalized first?** Everything after the first space is cut off. Then the characters `. , - ' ( ) [ ] `` ` `` are changed to spaces, and all spaces are removed.
3. **What counts as equal?** Two keys that have the same characters in the same order, in the same case.
4. **What information is thrown away?** The suffix, any second word of the name, and every bit of punctuation. After the cleanup you can not tell `Snedley` from `Snedley, Jr.`.
5. **Which mistake does the rule risk?** It fixes missed matches, and it makes false matches possible. Two people with the same last name and the same first name become one key.

Write your own answers in your log before you open the answer file.

## Trace one pair

The pair is `id` 427 and `id` 430. Do the table by hand first. Cover the last column, fill it in on paper, and then uncover it. I put brackets around the values in the cases, because a space at the end of a value is exactly the thing that your eyes skip.

| Step | Value before | Function | Value after |
| --- | --- | --- | --- |
| 1 | `Snedley` (427) and `Snedley, Jr.` (430) | read `last_name` | the same two values |
| 2 | `Snedley` and `Snedley, Jr.` | `LEFT` up to the first space | `Snedley` and `Snedley,` |
| 3 | `Snedley` and `Snedley,` | `TRANSLATE` punctuation to spaces | `Snedley` and `Snedley ` (one space at the end) |
| 4 | `Snedley` and `Snedley ` | `REPLACE` space with nothing | `Snedley` and `Snedley` |
| 5 | the two keys | `=` | equal |

The cases are `SG03-TRACE-RAW` for step 1, `SG03-TRACE-CUT` for step 2, `SG03-TRACE-TRANSLATE` for step 3 and `SG03-TRACE-REPLACE` for step 4. The case `SG03-TRACE-DECIDE` shows the decision of step 5, and it shows two more facts that I want you to look at before you decide anything: the raw strings are not equal, and the phone numbers of the two rows differ in the last digit.

So the names match, and the match proves less than it looks like. The suffix that the rule threw away is the one piece of the name that says father or son. Chapter 09 is about the other fields that can settle it.

## Compare the designs

Three designs find pairs of last names for the same first name. The strict design uses `=` on the raw text. The normalized design uses the key above. The Soundex design compares `SOUNDEX(last_name)`. I counted the pairs of rows that share a first name, over the whole customer table.

| Design | Matches found | False matches | Missed matches | Cost to run | Explain to a person |
| --- | --- | --- | --- | --- | --- |
| Strict | 3 pairs | none that I can see | 3 pairs with `Snedley, Jr.` | one comparison | easy: "the text is the same" |
| Normalized | 6 pairs | 0 known; the three new pairs are the suffix question | 0 | five string functions for each row | easy: "I took off the suffix and the punctuation" |
| Soundex | 6 pairs | 0 known, and Soundex can make some | 0 | one macro call for each row | hard: "the names sound alike" |

The counts come from `SG03-PAIRS-COUNT`. The three pairs that only the normalized design finds are listed by `SG03-PAIRS-NORM-ONLY`, and every one of them contains `id` 430. The case `SG03-PAIRS-SOUNDEX-ONLY` counts the pairs that Soundex finds and the normalized key does not, so you can see what the sound adds on this data.

The "false matches" column needs a warning. I can only call a match false if I know the truth, and the table has no column for the truth. "None that I can see" means that I looked at the pairs and did not find two people.

## Exercises

Run the cases in the container shell with `python3 exercises/run.py --guide 03`. With `--show` it prints each query and its rows. `ok` means the result agrees.

### Exercise 1: Drop the comma

Before you run it, **predict** the key for `id` 430 if the list of punctuation in `TRANSLATE` has no comma. Then **change** the query that way, and **check** whether the pair of `id` 427 and `id` 430 still matches. The guide case is `SG03-NO-COMMA`, and it builds on the chapter case `NB03-C014`. Which step of the trace is the one that breaks?

### Exercise 2: Edit the CSV

In your practice copy of `data/customers.csv`, **change** the last name of `id` 430 from `Snedley, Jr.` to `Snedley-Jr.`, with a hyphen and no space. **Predict** the key of that row before you run the normalized query. The case `SG03-CSV-EDIT` reads a small file with that one edit, `study-guides/cases/03/names-edit.csv`, and it builds on `NB03-C017`. A match that passed now fails. Why did the cut not help here?

### Exercise 3: Make a failure pass

The case file also has `id` 154, `Garcia Lopez`, and a new row `id` 9001 with `Garcia-Lopez`. To try it by hand, copy the line of `id` 154 to the end of your practice copy of `data/customers.csv`, and change its `id` to `9001` and its last name to `Garcia-Lopez`. They are the same family name, and the first-word key may not agree. **Predict** whether it does. Then **change** the key so that it uses the whole field and not the first word, and check the pair again. The case is `SG03-WHOLE-FIELD`, and it builds on `NB03-C017-compare`. What did you give up when you made the fail pass?

### Exercise 4: Swap the order

**Predict** whether `Garcia Lopez` and `Lopez Garcia` get the same Soundex code, and whether they get the same first-word key. Then run `SG03-REORDER` and read both. Which part of a name does each tool look at first? The chapter case `NB03-C026` is the one to compare it with.

## Failure modes and boundaries

- **SQL rule.** `=` compares every character, so a comma and a suffix make two names different. Evidence: `SG03-TRACE-DECIDE`, column `raw_equal`.
- **SQL rule.** A key that cuts at the first space discards everything after it. Evidence: `SG03-FIRST-WORD-LOSS`, which shows the two keys of `Garcia Lopez`.
- **SQL rule.** Soundex is defined by an algorithm, and two different names can share a code. Evidence: `SG03-SOUNDEX-FALSE`, where `Robert` and `Rupert` both get `R163`.
- **DuckDB rule.** `SOUNDEX` is not a built-in function here. The chapter creates it as a macro in its setup, so your own DuckDB session has none until you create it too. Evidence: `SG03-SOUNDEX-MACRO`, with this query: `SELECT function_type, internal FROM duckdb_functions() WHERE function_name = 'soundex'`.
- **DuckDB rule.** `LEFT` with a negative length counts from the end, so an unguarded cut with `INSTR(...) - 1` takes the wrong part of a name with no space. Evidence: `SG03-LEFT-NEGATIVE`.
- **This data.** Soundex finds no pair that the normalized key misses. Evidence: `SG03-PAIRS-SOUNDEX-ONLY`.

## Dialect notes

The SQL Server original had `SOUNDEX` built in, along with `DIFFERENCE`, which scores how close two codes are. DuckDB has neither, so this edition defines a `soundex` macro, and the macro gives the same codes for the names of the chapter. Its `LEFT` and `INSTR` are the same functions that the original used, and the `CASE` around the cut is there because `INSTR` returns 0 when the space is missing.

In another database, check three things before you trust a count. Does it have `SOUNDEX`, and does it follow the same rule for `H` and `W`? Does `LEFT` with a negative length fail or count from the end? Is the default comparison of text sensitive to case? Only these functions of the chapter matter here.

## Connections

Chapter 02 builds the cleanup functions that this guide used in one line. Chapter 09 is the one that answers the question this guide leaves open: which independent field, such as the phone or the address, confirms that `id` 427 and `id` 430 are one man or two. Chapter 10 turns a name match into a weight, and so a name match is one vote and not a verdict. Look for the course lab for this chapter in the curriculum in `docs/`.

## Self-check

1. Trace the pair `id` 427 and `id` 430 through the cut and the cleanup. What is the value of each row after each step?
2. Explain why two equal keys do not prove one person, and name one field in the same rows that argues against it.
3. A table of company contacts has `O'Brien-Smith` and `OBrien Smith`. Which design from this guide do you use, and what mistake do you risk?
4. What query would prove that Soundex adds no pairs that the normalized key misses, for a table you have not seen?
