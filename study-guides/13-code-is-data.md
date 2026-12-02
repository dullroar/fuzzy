# Study guide 13: Code Is Data Too

*Core question:* When is a query result the next query?

Chapter: [Code Is Data Too](../13-Code-Is-Data-Too.ipynb) · Answers: [answers/13.md](answers/13.md)

## What this guide is for

When you finish this guide, you can do these things:

- Explain why a name with a single quote breaks a statement that a query wrote, and say which function repairs it.
- Trace one customer from a stored name to a generated `INSERT` and then run the text that came out.
- Predict what a generator does with a `NULL`, and where in the text the `NULL` hides.
- Tell a hit from an artifact, and say why a count of hits can be larger than a count of artifacts.
- Say what a pattern search over XML or JSON text returns when a node is missing, doubled or spelled with another case.

Out of scope: a real XML or JSON parser, and any database that can run a string as SQL. Here every generated statement is read by you, and then pasted.

## Before you begin

Start the container and restore the practice copy of the data. The steps are on the page [docker/README.md](../docker/README.md), and I will not repeat them here.

Write your prediction down before you run anything. A guess you make after you see the answer is not a guess. Keep your log in a file outside the repository.

The words of this chapter:

- **Generator.** A query whose result is text that is itself a statement, one statement for each row.
- **Escape.** To double a single quote inside a string literal, so that the quote is data and not the end of the text.
- **Artifact.** A file of code (a report, a package, a view) that we search for the names of tables.
- **Hit.** One search term found in one artifact. One artifact can give more than one hit.
- **Catalog.** The list of the tables and views of the database itself, `information_schema.tables` here.

## The matching problem

This chapter does not compare two people. It compares two *texts*: the name of a table, and the contents of a file that may use it. The question is "which code breaks if I change this table?" The dirt is the dirt of text. A quote ends a string early, a `_` stands for any letter, an XML node is missing, and a file name has a comma where the dot should be.

Take the customer with `id` 329, Kaitlyn O'Connor. She is the only one of the 508 customers with a quote in a name, and that is exactly why she is a good pair to watch: a name on one side, and the statement that must store it on the other. The statement is correct only if the text that the database reads back is the name we started with. (The chapter asks you to find this bug. I would rather you break it on purpose, where nothing is lost.)

## The rule to identify

The main technique of this chapter is the generator: a `SELECT` that glues text around the values of a row. Answer the five questions for it.

1. **What is compared?** Nothing at first. The generator copies. The comparison comes later, when the generated search statements compare a search term to the contents of a file with `LIKE`.
2. **What is normalized first?** Each value, before it is glued in: a quote is doubled, a `NULL` becomes empty text, and an underscore in a search term gets a backslash.
3. **What counts as equal?** For the round trip, the stored name must equal the source name, character for character. For the search, `LIKE '%term%'` means "the term appears anywhere in the text."
4. **What information is thrown away?** The difference between a `NULL` and an empty text, once `COALESCE` has run. A substring search also loses where in the file the term was, and which longer name held it.
5. **Which mistake does the rule risk?** Both. A broken quote loses a row, or the whole script. A substring search can give a false hit (`Customer` inside `NormalizedCustomer`), and a missing escape can too.

Write your own answers in your log before you open the answer file.

## Trace one pair

The pair is customer `id` 329 and the statement that must store the name. Do the table by hand first. Cover the last two columns, fill them in on paper, and then uncover them. Each value has a case that proves it.

| Step | What | Before | Function | After | Case |
| --- | --- | --- | --- | --- | --- |
| 1 | the name | `last_name` of customer 329 | count the quotes | `O'Connor`, 1 quote | SG13-TRACE-RAW |
| 2 | glue, no escape | `O'Connor` | `'VALUES(''' \|\| last_name \|\| ''')'` | `VALUES('O'Connor')`, 3 quotes, not balanced | SG13-TRACE-UNESC |
| 3 | escape | `O'Connor` | `replace(last_name, '''', '''''')` | `O''Connor` | SG13-TRACE-REPLACE |
| 4 | glue, escaped | `O''Connor` | the same glue | `VALUES('O''Connor')`, 4 quotes, balanced | SG13-TRACE-ESC |
| 5 | the company | `NULL` | `coalesce(company_name, '')` | empty text; glued raw, the whole text is `NULL` | SG13-TRACE-COMPANY |
| 6 | the statement | the three parts | all three escaped and glued | `INSERT INTO ... VALUES('O''Connor', 'Kaitlyn', '')` | SG13-TRACE-STATEMENT |
| 7 | run it | the statement above | paste and run | 1 row stored, equal to the source name | SG13-TRACE-ROUNDTRIP |
| 8 | the decision | the statement of step 2 | paste and run | an error: unterminated string literal | SG13-TRACE-UNESC-RUN |

Step 2 is the failure. Steps 3 and 4 are the repair. Step 7 is the rule: a generated statement is good when it runs and reads back as the source. A balanced count of quotes is a cheap test that does not need to run anything, and it can catch the bug before the bug runs.

(Look at step 5. Why does one `NULL` in the middle make the whole statement `NULL`, and not just the company?)

## Compare the designs

There are two ways to ask "which code uses our tables?" The first is a hand-typed search for the one term you thought of. The second asks the catalog for every table and view, and writes one search statement for each. Both run against the same 17 artifacts. Each count comes from the case in the last column.

| Design | Result | Case |
| --- | --- | --- |
| Hand-typed, one term (`Customer`) | 8 hits, 8 artifacts | SG13-COUNT-HAND |
| Generated, one statement for each object of the catalog | 12 hits, 8 artifacts, 4 terms with a hit, 5 objects searched | SG13-COUNT-GEN |
| False hits of the hand-typed term, from longer names | 0 artifacts | SG13-COUNT-SUBSTR |

Now the questions of the template, in words:

- **Matches found.** Both find the same 8 artifacts. The generated design also says which object each artifact uses, and that is the information you need to plan a change.
- **False matches.** `Customer` is a piece of `NormalizedCustomer` and `CustomerCountByState`, so a substring search can blame the wrong table. In these 17 artifacts it does not, since every artifact that names a longer object also names `Customer` alone.
- **Missed matches.** The hand-typed search never asks about the other four objects. The generated design asks, and it can say that one of them has no hit at all.
- **Cost to run.** One statement against five. The data is small, and so is the difference.
- **Easy to explain.** The hand-typed one is easier. The generated one needs a sentence: "one search for each table, written by the catalog."

Notice that 12 hits is not the same as 8 artifacts. An artifact that uses two tables counts twice.

## Exercises

Run the cases in the container shell with `python3 exercises/run.py --guide 13`. With `--show` it prints each query and its rows. `ok` means the result agrees. The file for the edit is in `study-guides/cases/13/`.

### Exercise 1: Edit a CSV and break the generator

Open `study-guides/cases/13/names_edit.csv`. It holds four customers copied from the practice data (ids 3, 4, 329 and 428), and the company of customer 428 now reads `Mortimer Snedley's Estate`. Build on chapter case NB13-C039. A generator that escapes only the last name looks safe. Before you run it, **predict** how many of the four generated statements are broken on the original rows, how many on the edited file, and how many when all three values are escaped. Then **check** all three. Now make your own edit: add a quote to a first name instead. Which generator breaks? Cases: SG13-EX1-ORIG and SG13-EX1-EDIT.

### Exercise 2: Take out the COALESCE

Build on chapter case NB13-C039. **Predict** how many of the 508 statements come out `NULL` when the generator has no `COALESCE` at all, when only the company gets one, and when all three do. Then **check** the three counts in one row. Why does the company column alone not fix it? Case: SG13-EX2-NULLS.

### Exercise 3: Count hits, then count artifacts

Build on chapter case NB13-C079. **Change** the question to two search terms, `Customer` and `NormalizedCustomer`. Before you run it, **predict** the number of hits and the number of distinct artifacts. Then **check** both. Say which of the two answers "how many files must I open?" Case: SG13-EX3-DISTINCT.

### Exercise 4: Make a pattern fail on a capital

Build on chapter case NB13-C037-B7. The text now holds `<b>One</b> <B>Two</B> <b>Three</b>`. **Predict** how many `<b>` elements the pattern finds as written, and how many it finds with `(?i)` in front. Then **check** both, and say what XML would do with `<B>` as a name. Case: SG13-EX4-CASE.

### Exercise 5: Spell a JSON path with another case

Build on chapter case NB13-C031. A JSON path reads `$.customer.lastName`. **Change** it to `$.customer.lastname`, and **predict** whether you get a value, a `NULL` or an error. Then **check** both spellings side by side. Case: SG13-EX5-JSONPATH.

## Failure modes and boundaries

Each claim has a label and a case with the evidence.

1. **SQL rule.** A single quote inside a value ends the string literal early. Doubling the quote repairs it. Evidence: SG13-FM-QUOTE counts the customers whose generated text has an odd number of quotes, with and without the repair.
2. **SQL rule.** Gluing text to a `NULL` with `||` gives `NULL`. Evidence: SG13-FM-NULL. `concat()` skips the `NULL` instead, so the two spellings of "glue" do not agree.
3. **SQL rule.** In `LIKE`, `_` stands for any one character, so a search term with an underscore needs `ESCAPE`. Evidence: SG13-FM-UNDERSCORE.
4. **DuckDB rule.** `regexp_extract` returns the first match only, returns empty text (not `NULL`) for a missing node, and does not decode `&amp;`. Evidence: SG13-FM-XML. Check your own database before you trust any of the three.
5. **DuckDB rule.** `json_extract_string` gives `NULL` for a missing path, and an error for text that is not JSON. Evidence: SG13-FM-JSON-MISSING and SG13-FM-JSON-ERROR.
6. **This data.** The three SSIS file names have a comma where the dot should be, so a test on `FileName` finds none and a test on `FilePath` finds three. Evidence: SG13-FM-COMMA. A different file list would not have this noise.

## Dialect notes

The SQL Server original had an `XML` type with `.value()` and `.nodes()`, `QUOTENAME` for quotes, `+` to glue text, and `sys.objects` for the catalog. DuckDB has none of the first two. It has `regexp_extract` and `json_extract_string` in their place, `replace(text, '''', '''''')` for the quote, `||` to glue, and `information_schema.tables` for the catalog. In another database, look at what its glue does with a `NULL` (SQL Server has a setting for it), whether its XML functions decode entities, and whether a JSON function raises an error or returns `NULL` for broken text.

## Connections

The generator uses what [Function Junction](../02-Function-Junction.ipynb) taught about `NULL` and text functions, and the underscore trap is the wildcard idea of [Bad Characters](../08-Bad-Characters.ipynb) seen from the other side. The pipeline of [Tying It All Together](../12-Tying-It-All-Together.ipynb) is the kind of code that you would search for with the artifact search of this chapter. The last chapter, [Data Model](../14-Data-Model.ipynb), asks what in the model makes all of this easier.

## Self-check

1. Trace customer `id` 329 through the generator without the repair. How many quotes does the generated `VALUES(...)` text hold, and is that count balanced?
2. Explain why `COALESCE` must wrap each value, and not the whole statement.
3. A new table is called `Order_Items`, and one artifact reads `OrderXItems`. Does your generated search for the new table hit that artifact? Say how you know.
4. Which query would prove that a hit count and an artifact count differ for one search term, or for two? Write it, then compare it with the cases.
