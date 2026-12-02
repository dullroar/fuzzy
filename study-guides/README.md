# Study guides

A study guide goes with one chapter of the book. You read the chapter first, or have it open beside the guide, and you keep the container running. The guide does not repeat the chapter. It makes you do four things: **identify the rule, trace one pair, predict before the run, and prove the claim.**

Chapter 00 has no guide: the container page `docker/README.md` is the start. Fourteen chapters do, and they are in the table below.

## How every guide works

Every guide has the same eleven parts, in the same order, so that you always know where to look.

1. **What this guide is for.** Three to five things you will be able to do when you finish, and one line on what is left out.
2. **Before you begin.** How to start the container and get a fresh practice copy of the data, and the one habit that matters: write your prediction down before you run anything. The five words of the chapter are here too.
3. **The matching problem.** Which fields the chapter compares, what kind of dirt is in them, and one real pair of rows that shows it.
4. **The rule to identify.** Five questions about the main technique: what is compared, what is cleaned first, what counts as equal, what is thrown away, and which mistake the rule risks, a false match or a missed one.
5. **Trace one pair.** One fixed pair of rows and a table that follows them step by step to a decision. Do it by hand before you look at the values.
6. **Compare the designs.** Two ways to make the same match, side by side, with real counts.
7. **Exercises.** Three to five. Each tells you what to predict, what to change and how to check. At least one has you edit a CSV.
8. **Failure modes and boundaries.** Claims about behavior, each labeled **SQL rule**, **DuckDB rule** or **this data**, each with the query that is the evidence.
9. **Dialect notes.** What the SQL Server original did, what DuckDB does and what to look for in your own database.
10. **Connections.** Where else the rule shows up.
11. **Self-check.** Four questions: trace, explain, transfer and evidence.

The answers are in `answers/NN.md`, not in the guide. Open one only after you write your own. Each number in a guide is the result of a case in `cases/NN/`, and the container runs it.

## The guides

| Guide | Chapter | Core question |
| --- | --- | --- |
| [01-select-review.md](01-select-review.md) | [01 A SELECT Review](../01-A-SELECT-Review.ipynb) | What does a query promise about rows and their order, and what does it leave to chance? |
| [02-functions.md](02-functions.md) | [02 Function Junction](../02-Function-Junction.ipynb) | Which function changes a value, which changes only its shape, and what does NULL do to each? |
| [03-names.md](03-names.md) | [03 Names, Names, Names](../03-Names-Names-Names.ipynb) | When are two names the same person? |
| [04-locations.md](04-locations.md) | [04 Location, Location, Location](../04-Location-Location-Location.ipynb) | Which part of an address names a place, and which part is only spelling? |
| [05-email.md](05-email.md) | [05 Email](../05-Email.ipynb) | Which parts of an email address matter for a match? |
| [06-phone-numbers.md](06-phone-numbers.md) | [06 Phone Numbers](../06-Phone-Numbers.ipynb) | What is left of a phone number when you keep only the digits? |
| [07-dates.md](07-dates.md) | [07 Dates, Dates, Dates](../07-Dates-Dates-Dates.ipynb) | Which date did the text mean? |
| [08-bad-characters.md](08-bad-characters.md) | [08 Bad Characters](../08-Bad-Characters.ipynb) | Which characters are in the field that you can not see? |
| [09-orthogonal-data.md](09-orthogonal-data.md) | [09 Orthogonal Data](../09-Orthogonal-Data.ipynb) | Which independent fields can confirm a match, and which can reject one? |
| [10-scoring.md](10-scoring.md) | [10 The Big Score](../10-The-Big-Score.ipynb) | How do weights turn weak signals into a decision, and where is the threshold? |
| [11-data-quality.md](11-data-quality.md) | [11 Data Quality, or GIGO](../11-Data-Quality-Or-GIGO.ipynb) | How do you measure the dirt before you match? |
| [12-pipeline.md](12-pipeline.md) | [12 Tying It All Together](../12-Tying-It-All-Together.ipynb) | Does the whole pipeline find the right pairs, and can you explain each one? |
| [13-code-is-data.md](13-code-is-data.md) | [13 Code Is Data Too](../13-Code-Is-Data-Too.ipynb) | When is a query result the next query? |
| [14-data-model.md](14-data-model.md) | [14 Data Model](../14-Data-Model.ipynb) | What in the model makes matching possible, and what makes it hard? |

## Check a guide

`python3 study-guides/check_guides.py NN` checks one guide, and `--all` checks all of them and this table. `python3 exercises/run.py --guide NN` runs the cases of a guide. Add `--show` to see each query and the rows it returns.
