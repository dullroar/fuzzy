# Study guide 04: Location, Location, Location

*Core question:* Which part of an address names a place, and which part is only spelling?

Chapter: [Location, Location, Location](../04-Location-Location-Location.ipynb) · Answers: [answers/04.md](answers/04.md)

## What this guide is for

When you finish this guide, you can do these things:

- Say which pieces of an address you compare as they are, and which you must clean first.
- Explain why a strict address match finds nothing where a person sees an obvious match.
- Trace one pair of rows through a ZIP cut, an address cut and a cleanup by hand.
- Predict when a prefix match misses a pair, and when it joins a pair that it should not.
- Write the query that proves a claim about an address rule.

Out of scope: names (chapter 3), phone numbers (chapter 6) and scoring (chapter 10). Here we only look at where a person lives.

## Before you begin

Start the container and restore the practice copy of the data. The steps are on the page [docker/README.md](../docker/README.md), and I will not repeat them here. Do that first and come back.

Write your prediction down before you run anything. A guess you make after you see the answer is not a guess. Keep your log in a file outside the repository.

The words of this chapter:

- **Prefix.** The first *n* characters of a value, cut with `LEFT(value, n)`.
- **Normalize.** Change both sides to one agreed spelling before you compare them.
- **ZIP5.** The first five characters of a postal code. The "+4" part is dropped.
- **Abbreviation.** A short form such as `Rd` for `Road`.
- **Fan-out.** One row that matches more than one row on the other side.

## The matching problem

This chapter compares two things: the street line and the postal code. Both are typed by people, so both come in more than one spelling. The customer table has `ZIP` as five digits. The incoming table has the nine-character form, `87740-0956`. The customer table says `Rd`. The incoming table says `Road`.

Take the customer with `id` 426 and the incoming row with `incoming_id` 6. Both are Blanche Snedley, in Raton. A person reads the two addresses as one place in a second. But `=` does not read. It compares characters, and the characters are different.

The dirt here is not a typo. It is a legal spelling difference, and that is harder to fix than a typo. Nothing is wrong with either row. They just do not agree on how to write the same place.

## The rule to identify

The main technique of this chapter is the prefix match: cut each side to a fixed length, then compare the cuts. Answer the five questions for it.

1. **What is compared?** The first five characters of the postal code, and the first ten characters of the street line.
2. **What is normalized first?** Nothing, in the plain version. The cut is the only change. A second design (below) replaces the abbreviations first.
3. **What counts as equal?** Two cuts are equal when every character of the cut is equal. Case counts, and so do spaces.
4. **What information is thrown away?** Everything after the cut. After the address cut, the suffix is gone, and so is the difference between `Road` and `Rd`. After the ZIP cut, the "+4" is gone.
5. **Which mistake does the rule risk?** A missed match if the difference falls inside the cut (the house number, for example). A false match if the difference falls outside it.

Write your own answers in your log before you open the answer file.

## Trace one pair

The pair is customer `id` 426 and incoming `incoming_id` 6. Do the table by hand first. Cover the last column, fill it in on paper, and then uncover it. Each value has a case that proves it.

| Step | Value before | Function | Value after | Case |
| --- | --- | --- | --- | --- |
| 1 | `443 Arroyo Rd` and `443 Arroyo Road` | `=` | not equal | SG04-TRACE-ADDR |
| 2 | `87740` and `87740-0956` | `LEFT(zip, 5)` on both | `87740` and `87740` | SG04-TRACE-ZIP5 |
| 3 | `443 Arroyo Rd` and `443 Arroyo Road` | `LEFT(address, 10)` on both | `443 Arroyo` and `443 Arroyo` | SG04-TRACE-LEFT10 |
| 4 | `443 Arroyo Road` (incoming) | `replace_ci(address, ' Road', ' Rd')` | `443 Arroyo Rd` | SG04-TRACE-NORM |
| 5 | the pair, with both cuts and the name | join | one pair | SG04-TRACE-DECISION |

Step 1 is the failure that starts the chapter. Steps 2 and 3 are the repair by cutting. Step 4 is the repair by cleaning. Step 5 is the decision: both cuts agree, the names agree, so the pair is a match.

(Look at step 3 once more. Does the cut keep the part that differs, or throw it away? That is the whole trick, and the whole risk.)

## Compare the designs

There are three ways to match the address. The first is strict equality. The second is the prefix cut. The third is a cleanup of the abbreviations, then strict equality. All three use the ZIP5 cut. The counts come from the cases named in the last column.

| Design | Snedley pairs | All name-free pairs | Cases |
| --- | --- | --- | --- |
| Strict `=` on the address | 0 | 18 | SG04-COUNT-STRICT, SG04-COUNT-ANY-STRICT |
| Prefix, `LEFT(address, 10)` | 10 | 70 | SG04-COUNT-PREFIX, SG04-COUNT-ANY-PREFIX |
| Clean `Road` to `Rd`, then `=` | 10 | 58 | SG04-COUNT-NORM, SG04-COUNT-ANY-NORM |

Read the columns like this. "Snedley pairs" asks for the same first and last name, and it stays on one family. "All name-free pairs" drops the name test and counts every incoming row against every customer, so it shows how much the address and ZIP alone let through.

Now the four questions of the template, in words:

- **Matches found.** Strict finds the fewest, and the prefix finds the most.
- **False matches.** The prefix cut is the loosest, so it has the most room for them. The exercises make one for you.
- **Missed matches.** Strict misses the whole Snedley family. The cleanup misses any abbreviation that you did not list.
- **Cost to run.** All three are one join. The cleanup does a text replace for each row, so it costs the most, but not enough to matter at this size.
- **Easy to explain.** Strict and cleanup are easy: "same text after we agree on a spelling." The prefix is harder: "same, as far as the tenth character."

Notice that ten Snedley pairs is not ten people. The customers 427, 428 and 429 are three rows with the same name and address, and the incoming rows 7, 8 and 9 are three more. Three times three is nine, plus one for Blanche. Chapter 9 comes back to this.

## Exercises

Run the cases in the container shell with `python3 exercises/run.py --guide 04`. With `--show` it prints each query and its rows. `ok` means the result agrees. The files for the edits are in `study-guides/cases/04/`.

### Exercise 1: How long can the prefix be?

Build on chapter case NB04-C028. The chapter cuts at ten characters. Before you run it, **predict** the longest cut that still gives ten Snedley pairs. (The two spellings differ at one place. Count to it.) Then **change** the `10` to the number you chose, in both `LEFT` calls, and **check** the count. Try one more than your number. Cases: SG04-EX1-LEN12 and SG04-EX1-LEN13.

### Exercise 2: Break a match by editing a CSV

Open the small file `study-guides/cases/04/incoming_edit.csv`. It is an edited copy of two incoming rows, and its row 6 now says `4430 Arroyo Road`, with an extra zero in the house number. **Predict** whether the prefix match still joins customer 426 to this row. Then keep the query as it is, read the edited file in place of the incoming table, and **check** the pair count. (Make your own edit too: change the zero to another digit and see if anything moves.) Case: SG04-EX2-MISS, built on NB04-C028.

### Exercise 3: Make a false match pass, then stop it

Row 16 of the same file says `443 Arroyo Lane`. That is a different street. **Predict** what the prefix match does with it, and then what the cleanup design does. Run both and **check** the counts. Cases: SG04-EX3-FALSE and SG04-EX3-NORM, built on NB04-C028 and NB04-C018.

### Exercise 4: The leading zero

Build on chapter case NB04-C025-ZERO. The incoming ZIP `07009-3423` is cut to five characters and turned into a number. **Predict** whether the five characters equal that number written back as text. Then **check** it. If your ZIP column were a number from the start, what would you lose? Case: SG04-EX4-ZERO.

## Failure modes and boundaries

Each claim has a label and a case with the evidence.

1. **SQL rule.** A ZIP5 cut loses the "+4" part, so two different full codes can become one. Evidence: SG04-FM-PLUS4 finds `87740-0956` and `87740-0957` under one cut.
2. **This data.** A Canadian postal code is not cut well at five characters. Evidence: SG04-FM-CANADA shows `E9E 0B6-6438` becoming `E9E 0`. Only one incoming row has this problem, so the data does not punish you for it.
3. **DuckDB rule.** `LIKE` is case-sensitive, and `ILIKE` is not. The same three keywords find 15 rows with one and 19 with the other. Evidence: SG04-FM-LIKE and SG04-FM-ILIKE. Check your own database, because the default differs.
4. **SQL rule.** A blind replace of a keyword changes words that only contain it. Evidence: SG04-FM-NAIVE turns `Southern` into `Sern` and `Interstate` into `InterSt`. The chapter calls this "Ooops!", and it is.
5. **This data.** Only the incoming state `NB` and the missing state fail to join the abbreviation table. Evidence: SG04-FM-STATE. A different file would fail in other places.

## Dialect notes

The SQL Server original used `LEFT` and nested `REPLACE` calls, and its `LIKE` ignored case under the default collation. DuckDB has `LEFT` and `REPLACE` too, but its `LIKE` is case-sensitive, so the chapter uses `ILIKE`. DuckDB has no case-insensitive `REPLACE`. This edition defines a small macro, `replace_ci`, with `regexp_replace` and the `i` flag. In another database, look for the collation of the column first, and for a case-insensitive replace second. Postgres has `ILIKE`; SQL Server and MySQL usually decide by collation.

## Connections

Cut, clean, then compare: you will use that order again for names (chapter 3), phone numbers (chapter 6) and dates (chapter 7). The false-match risk is the reason chapter 9 asks for a second, independent field, and chapter 10 turns the "close enough" cut into a score. Read [Orthogonal Data](../09-Orthogonal-Data.ipynb) when you want to see where the address stops being enough on its own.

## Self-check

1. Trace the pair `id` 426 and `incoming_id` 6 through the ZIP cut and the address cut. What are the four cut values?
2. Explain why the strict design finds no Snedley pair, even though both rows describe one house.
3. A new file has the street `1200 Oak Street` in one row and `1200 Oak Avenue` in another, and both in one ZIP. Does the ten-character prefix join them, and is that join right?
4. Which query would prove that the ZIP cut joins two different full codes? Write it, then compare it with the cases.
