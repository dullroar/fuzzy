# Study guide 05: Email

*Core question:* Which parts of an email address matter for a match?

Chapter: [Email](../05-Email.ipynb) · Answers: [answers/05.md](answers/05.md)

## What this guide is for

When you finish this guide, you can do these things:

- Say which parts of an address you may change before a comparison, and which parts you must leave alone.
- Explain why removing every period from an address can join two different domains.
- Trace one pair of rows through a validity test and two period rules by hand.
- Predict what a missing (`NULL`) address does to a validity test and to an `IN` list.
- Write the query that proves a claim about an email rule.

Out of scope: names (chapter 3), phone numbers (chapter 6) and scoring (chapter 10). Here we only look at the address text.

## Before you begin

Start the container and restore the practice copy of the data. The steps are on the page [docker/README.md](../docker/README.md), and I will not repeat them here. Do that first and come back.

Write your prediction down before you run anything. A guess you make after you see the answer is not a guess. Keep your log in a file outside the repository.

The words of this chapter:

- **Local part.** The text before the `@`.
- **Domain.** The text after the `@`. It has periods of its own.
- **Normalize.** Change both sides to one agreed spelling before you compare them.
- **Validity test.** A cheap check that an address has the parts an address must have.
- **`NULL`.** A missing value. It is not an empty string, and it is not `false`.

## The matching problem

This chapter compares one field: the email address. It looks like the easiest field in the book, because there is one short string and no street suffixes to argue about. The dirt is of two kinds. Some addresses are spelled in more than one way (periods, case, spaces, angle brackets). And some are not addresses at all.

Take the customer with `id` 228, Donte Kines, whose address is `dkines@example.com`, and the incoming row with `incoming_id` 19, also Donte Kines, whose address is `dkines@examplecom`. The dot before `com` is gone. A person sees a typo. A period rule sees a match, and that is the trouble.

Nothing in the data tells the query that row 19 is wrong. Only the rule you write can say so.

## The rule to identify

The main technique of this chapter is "remove the periods, then compare". Answer the five questions for it.

1. **What is compared?** The whole address, after the periods are gone.
2. **What is normalized first?** The periods, and only the periods, in the plain version. A second design (below) tests validity first and removes periods from the local part only.
3. **What counts as equal?** Two strings are equal when every remaining character is equal. Case counts. So do spaces.
4. **What information is thrown away?** Where the periods were. The text `sam.lee` and `samlee` become one string, and so do two different domains.
5. **Which mistake does the rule risk?** A false match, when a period was the only difference between two mailboxes. A missed match, when the difference is something the rule does not touch, such as case.

Write your own answers in your log before you open the answer file.

## Trace one pair

The pair is customer `id` 228 and incoming `incoming_id` 19. Do the table by hand first. Cover the last column, fill it in on paper, and then uncover it. Each value has a case that proves it.

| Step | Value before | Function | Value after | Case |
| --- | --- | --- | --- | --- |
| 1 | `dkines@example.com` and `dkines@examplecom` | `=` | not equal | SG05-TRACE-EQ |
| 2 | `dkines@examplecom` (incoming) | `strpos` for `@`, then for `.` | `7` and `0` | SG05-TRACE-PARTS |
| 3 | both addresses | `replace(email, '.', '')` | `dkines@examplecom` and `dkines@examplecom` | SG05-TRACE-STRIP |
| 4 | both addresses | periods removed from the local part only | `dkines@example.com` and `dkines@examplecom` | SG05-TRACE-LOCAL |
| 5 | the pair, with the validity test | join | no pair | SG05-TRACE-DECISION |

Step 1 is where a strict match stops. Step 2 is the validity test: a `0` means the text is not there, and the incoming address has no period at all. Step 3 is the plain period rule, and it says "same". Step 4 is the safer rule, and it says "different". Step 5 is the decision. The pair is dropped, because the incoming address fails the test. Without the test, the join would keep it: SG05-TRACE-NOVALID gives one pair.

(Look at step 3 once more. The rule did not fail. It did exactly what you told it to, and that is the whole risk.)

## Compare the designs

There are four ways to match the address. The first is strict equality. The second removes every period. The third removes every period, but only for rows that pass the validity test. The fourth removes periods from the local part only. The counts come from the cases named in the last column.

| Design | Pairs | False pairs | Cases |
| --- | --- | --- | --- |
| Strict `=` | 38 | 0 | SG05-COUNT-STRICT |
| Remove every period | 39 | 1 | SG05-COUNT-STRIP, SG05-TRACE-NOVALID |
| Remove every period, valid rows only | 38 | 0 | SG05-COUNT-STRIP-VALID |
| Remove periods from the local part only | 38 | 0 | SG05-COUNT-LOCAL |

The false pair in the second row is the Kines pair of the trace, and nothing else. Now the questions of the template, in words:

- **Matches found.** On this data, all four designs find the same 38 true pairs. SG05-COUNT-GAIN shows that the period rules find no true pair that strict equality misses.
- **False matches.** Only the plain period rule makes one.
- **Missed matches.** All four miss an address that differs in case or in padding. A `lower(trim(...))` design (SG05-COUNT-LOWTRIM) also finds 38, and the exercises show where it differs.
- **Cost to run.** Each design is one join with a text function on each side. At this size the difference does not matter.
- **Easy to explain.** Strict is easiest. "Local part only" is the next, because you can say it in one sentence to a person who owns the mailbox.

Notice that 38 pairs is not 38 people. Four customer rows and four incoming rows share `mortimer.snedley@example.com`, and four times four is sixteen pairs. SG05-FM-FANOUT shows it. Chapter 9 comes back to this.

## Exercises

Run the cases in the container shell with `python3 exercises/run.py --guide 05`. With `--show` it prints each query and its rows. `ok` means the result agrees. The edited rows are in `study-guides/cases/05/incoming_edit.csv`.

### Exercise 1: Edit a CSV and watch the rules disagree

Build on chapter case NB05-C011-variants. Open `study-guides/cases/05/incoming_edit.csv`. It is an edited copy of three incoming rows (6, 7 and 8). Row 6 lost the period in `mortimer.snedley`, row 7 has capital letters, and row 8 has a space at each end. Before you run it, **predict** which of three rules (strict, remove periods, `lower(trim(...))`) joins each row to the four Snedley customers. Then **change** one row of your own, for example by adding a second space in the middle, and **check** the three counts again. Case: SG05-EX1-EDIT.

### Exercise 2: Make a false match pass, then stop it

Build on chapter case NB05-C002-domain. The same file has row 19 (`dkines@examplecom`) and row 35 (`d.kines@example.com`). **Predict** what the plain period rule does with each, and then what the local-part rule does. Run both and **check** the counts. Row 35 is worth a second look: is a join there right? Case: SG05-EX2-DOMAIN.

### Exercise 3: The missing address

Build on chapter case NB05-C005-missing. Rows 40 (an empty address) and 41 (`lee.example.test`) are in the same file. **Predict** which of them the validity test reports as invalid. Then **check** it, and write down what you would do to report the other one. Case: SG05-EX3-NULL.

### Exercise 4: The `IN` list with a hole

Build on chapter case NB05-C014-null. The chapter compares one incoming address with a home address and a work address. **Predict** the answer of `IN` when the list holds one real address and one `NULL`, for an address that is on the list and for one that is not. Then **change** `IN` to `NOT IN` and **check** what you get. Case: SG05-EX4-IN.

## Failure modes and boundaries

Each claim has a label and a case with the evidence.

1. **SQL rule.** Removing every period also removes the periods of the domain, so two domains can become one. Evidence: SG05-FM-DOMAIN shows `dana@example.test` and `dana@exampletest` equal without periods.
2. **SQL rule.** A test that uses `strpos` on a `NULL` address gives `NULL`, not `true`, so the address is not flagged. Evidence: SG05-FM-NULL.
3. **SQL rule.** The period rule treats `sam.lee@` and `samlee@` as one mailbox. Whether that is true depends on the mail provider, not on SQL. Evidence: SG05-FM-PERIODS.
4. **DuckDB rule.** `=` on text is case-sensitive, so `Pat.Lee@Example.test` does not equal `pat.lee@example.test` until you call `lower`. Check your own database, because the default differs. Evidence: SG05-FM-CASE.
5. **This data.** Only one incoming address fails the validity test. Evidence: SG05-FM-INVALID. A different file would fail in other places.
6. **This data.** One address is shared by four customer rows and four incoming rows. Evidence: SG05-FM-FANOUT.

## Dialect notes

The SQL Server original used `CHARINDEX` to find the `@` and the period, `REPLACE` to remove them, and `DECLARE` for the sample values. DuckDB has `strpos` in place of `CHARINDEX`, and `translate` and `split_part` for the cleanup. It has no `DECLARE`, so the chapter names its sample values with a `WITH` clause. In another database, look at the collation of the column first, because it decides whether `Pat.Lee` equals `pat.lee`. Look at the `NULL` rule second. SQL Server and DuckDB both give `NULL` for a missing address, and both drop the row from a `WHERE` filter.

## Connections

Clean, then compare: you used that order for addresses (chapter 4) and you will use it again for phone numbers (chapter 6). The fan-out of the Snedley rows is the reason chapter 9 asks for a second, independent field. Chapter 10 turns "close enough" into a score. Read [Orthogonal Data](../09-Orthogonal-Data.ipynb) when you want to see where an address stops being enough on its own.

## Self-check

1. Trace the pair `id` 228 and `incoming_id` 19 through the period rule and the local-part rule. What are the two cleaned values of the incoming address?
2. Explain why the plain period rule counts 39 pairs and the safer designs count 38.
3. A new file has `kim.lee@mail.test` in one row and `kimlee@mail.test` in another. Do you join them, and what would you want to know first?
4. Which query would prove that a `NULL` address passes the validity test unflagged? Write it, then compare it with the cases.
