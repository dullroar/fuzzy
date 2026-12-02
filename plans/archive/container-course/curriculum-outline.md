# Curriculum outline

Read me when: you write or check `docs/curriculum.md`.

The curriculum turns the book, the study guides, the course labs and the container into a course that one person can follow alone. It changes none of them. It gives order, pace and a way to know that the work is done. Write as `voice.md` says for guides.

## Required sections, in this order

1. `# Curriculum`, with a subtitle line that names the book and "a 14-week self-study course".
2. `## Who this is for`. A person who can write a `SELECT` with a `JOIN` and wants to match dirty data. What is needed: Docker, this repository, about 6 hours a week. What is not needed: a database server, an account, SQL Server.
3. `## What you will be able to do`. Five to seven outcomes. Each is a thing to do, and each maps to at least one week.
4. `## How every week works`. The same four steps each week: read the chapter and run its cells in the container; do the guide's trace by hand; write predictions, then run the exercises; prove one claim with a query. Say where the reader keeps a log (a file in a folder of the reader's own, outside the repository, with the prediction written before the run).
5. `### How much to do`. Three tiers: **Required** (about 6 hours: the chapter, the guide's trace, the first two guide exercises), **Choose one** (about 2 hours: the course lab, or the other guide exercises), **Optional** (the dialect notes against another database, the original SQL Server scripts in `Setup/`).
6. `## Week by week`. One table with the columns Week, Question, Read, Do. The rows are below. Each Read cell links the chapter and the guide. Each Do cell links the guide exercises and the course lab files of that week (from `Course/Lab-Files-For-Students/`), where one exists.
7. `## The capstone`. What the reader gets (`data/capstone/`), what to produce (a scoring query, a threshold, and a short defense of each weight), how to check it (`python3 exercises/run.py --course capstone` reports found, missed and false matches against the truth file), and what a pass is.
8. `## Assessment`. A self-assessment rubric with four rows (correct result, prediction habit, evidence for claims, explanation to a person) and three levels. A midpoint check after week 7 and the capstone at the end.
9. `## If you get stuck`. Restore the practice copy, read the error text, find the case ID, compare with the answer file. Where the answers are and when to open them.
10. `## Scope`. What the course does not teach (statistics of record linkage, machine learning matchers, performance tuning) with one line for each.

## The weeks

The order follows `_toc.yml`. Dates come before Email.

| Week | Part | Chapter | Question to use |
| --- | --- | --- | --- |
| 0 | Setup | 00 Preface | Can you start the container, run one query, change one CSV value and restore it? |
| 1 | Review | 01 A SELECT Review | What does a query promise about rows and their order, and what does it leave to chance? |
| 2 | Review | 02 Function Junction | Which function changes a value, which changes only its shape, and what does NULL do to each? |
| 3 | Various Data Problems | 03 Names | When are two names the same person? |
| 4 | Various Data Problems | 04 Location | Which part of an address names a place, and which part is only spelling? |
| 5 | Various Data Problems | 07 Dates | Which date did the text mean? |
| 6 | Various Data Problems | 05 Email | Which parts of an email address matter for a match? |
| 7 | Various Data Problems | 06 Phone Numbers | What is left of a phone number when you keep only the digits? Midpoint check. |
| 8 | Various Data Problems | 08 Bad Characters | Which characters are in the field that you can not see? |
| 9 | Various Data Problems | 09 Orthogonal Data | Which independent fields can confirm a match, and which can reject one? |
| 10 | Bringing It Together | 10 The Big Score | How do weights turn weak signals into a decision, and where is the threshold? |
| 11 | Bringing It Together | 11 Data Quality | How do you measure the dirt before you match? |
| 12 | Bringing It Together | 12 Tying It All Together | Does the whole pipeline find the right pairs, and can you explain each one? |
| 13 | Bringing It Together | 13 Code Is Data Too, 14 Data Model | When is a query result the next query, and what in the model makes matching hard? |
| 14 | Capstone | all | Can a stranger run your match and get your result? |

## Rules

- Every chapter from 00 to 14 and every study guide appears in the table at least one time.
- Every course lab file in `Course/Lab-Files-For-Students/` appears in a Do cell.
- Each link is relative and resolves. `python3 study-guides/check_guides.py --curriculum` checks the sections, the 15 rows and the links.
- The file starts with front matter that has a `gist` line, as the other files in `docs/` do. Run `python3 scripts/build_context_indexes.py` after you add it.
