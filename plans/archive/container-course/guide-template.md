# Study guide template

Read me when: you write or check a study guide in `study-guides/`.

A guide is `study-guides/NN-<slug>.md` for chapter `NN`. It is for a reader who has the chapter open and the container running. It does not repeat the chapter. It makes the reader do four things: **identify the rule, trace one pair, predict before the run, prove the claim.**

Length: 1200 to 2200 words. Write as `voice.md` says for guides.

## Front of the file

```markdown
# Study guide NN: <chapter title>

*Core question:* <one question, from the step file>

Chapter: [<chapter title>](../NN-<notebook name>.ipynb) · Answers: [answers/NN.md](answers/NN.md)
```

## The eleven sections, in this order, with these headings

1. `## What this guide is for`. Three to five outcomes, each one a thing the reader can do ("Explain why ..."). One line on what is out of scope.
2. `## Before you begin`. How to start the container and restore the practice copy (link to `docker/README.md`, do not repeat it). The prediction rule: write the prediction down before the run. The vocabulary of this chapter, five terms at most.
3. `## The matching problem`. Which fields this chapter compares, what kind of dirt is in them, and one real pair of rows from the data (by `id`) that shows the problem.
4. `## The rule to identify`. For the chapter's main technique, answer five questions: What is compared? What is normalized first? What counts as equal? What information is thrown away? Which mistake does the rule risk, a false match or a missed match?
5. `## Trace one pair`. One fixed pair of records, named by `id`. A table with one row for each transformation: the value before, the function, the value after. The reader does it by hand first. The last row is the decision. A case in `study-guides/cases/NN/` proves each value in the table.
6. `## Compare the designs`. Two ways to do the match from the chapter (for example strict and fuzzy). Compare them in a table by: matches found, false matches, missed matches, cost to run, and how easy the result is to explain to a person. Use real counts from a case.
7. `## Exercises`. Three to five exercises. Each has: the prediction to write first, the thing to change (a value in a copy of a CSV, or one part of the query), and the check that shows the result. At least one exercise edits a CSV. At least one makes a match fail that passed before, or pass that failed before. Link each exercise to its guide case ID and to the chapter case it builds on.
8. `## Failure modes and boundaries`. Three to six claims about behavior. Label each one **SQL rule** (true in any standard database), **DuckDB rule** (true here, check your own database), or **this data** (true only because of the rows we have). Give the query that is the evidence for each.
9. `## Dialect notes`. What the SQL Server original did, what DuckDB does, and what to look for in another database. Short. Only the functions of this chapter.
10. `## Connections`. Other chapters and guides that use this rule, and the course lab for this chapter (if one exists).
11. `## Self-check`. Four questions: one trace question, one explanation question, one transfer question (the rule on data the reader has not seen), one evidence question ("what query would prove ...?"). The answers go in `study-guides/answers/NN.md`, not in the guide.

## Cases

`study-guides/cases/NN/cases.json` uses the format of `exercises/cases/NN/cases.json`. Case IDs start with `SG<NN>-`. `python3 exercises/run.py --guide NN` runs them. Each number or value that the guide states as a result has a case. A case for an exercise holds the result after the change, so the answer file can cite it.

## Rules

- A result in a guide is a result from the container. Run it. Do not copy a number from the chapter text without a case.
- Use only synthetic rows from `data/`. Name a row by `id`, not by a line number.
- Do not change the chapter, its cases or `data/`. If the chapter has a defect, write it in `study-guides/cases/NN/handoff.md` (case ID, what is wrong, the evidence) and continue.
- Do not put an answer to a self-check question or an exercise in the guide.
- Links are relative and must resolve. `python3 study-guides/check_guides.py NN` checks the headings, the links, the case IDs and the answer file.
