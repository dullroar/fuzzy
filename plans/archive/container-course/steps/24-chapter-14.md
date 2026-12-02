---
id: 24-chapter-14
status: done
depends_on: [02-container, 03-runner]
touches:
  - 14-Data-Model.ipynb
  - exercises/cases/14/*
  - sql/chapters/14/*
  - data/samples/14/*
  - exercises/original-text/14.tsv
lane: none
gate: python3 exercises/check_voice.py 14 && python3 exercises/container.py exec -- python3 exercises/run.py 14
requirements: [R1, R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-02T01:13:47Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Chapter 14: run in the container on its own data, and give the added text the author's voice

Chapter 14, *Data Model*, notebook `14-Data-Model.ipynb`. Read `plans/container-course/voice.md` and `spec.md` R2 and R3 first.

Run this chapter in the container with `python3 exercises/container.py exec -- python3 exercises/run.py 14`.

## Change

Do the three parts in this order. Commit after each part.

1. **Container check.** Look at each code cell and each case in `exercises/cases/14/cases.json` for a thing that depends on the host: an absolute path, a home directory, the current date or time, a time zone, a locale, a network address, a file outside the repository. Repair each one so that the result is the same on any machine. If an example needs a file that does not exist, add a synthetic sample file in `data/samples/14/` with a `README.md` beside it (columns, where the example uses it). For each case that expects an error, compare the error text that the notebook shows the reader with the message in the container, and make them agree (`"error": "text"` in the case). Write `exercises/cases/14/container.md`: one table row for each finding (case ID, what depended on the host, the repair), or the line `No host dependence found.` and the date. A code cell or case that you change must be named there by its case ID.
2. **Voice pass.** Reword the paragraphs that plan `csv-duckdb` added (the predict, change and check prompts, the `**DuckDB:**` notes, the transitions) as `voice.md` says. `python3 exercises/check_voice.py 14` prints how many paragraphs are original and how many are added. Read three or four original paragraphs near each added one before you reword it. Do not change an original paragraph, a code cell, a case ID, a number or a result. If an added paragraph states a fact that is wrong, repair the fact and add a row to `exercises/cases/14/defects.md`.
3. **This chapter.** No extra work for this chapter.

## Do not change

- Original paragraphs, except where part 3 says so. Each such change needs a row in `exercises/original-text/14.tsv`.
- What a query teaches. `exercises/run.py`, `exercises/notebook.py`, `data/*.csv` (the six canonical files), other chapters.
- If a shared file has a defect that stops your gate, do not change it. Write the file, the failing input and the necessary change under "Resume notes", commit, and stop as blocked.

## Done when

- The gate passes: the voice check on the host and all cases and the notebook of chapter 14 in the container.

## Record

Write the gate command, the result and the date here when the gate passes. If you cannot finish, write what remains under "Resume notes".

## Resume notes

Part 1 (container check) is done and committed: `exercises/cases/14/container.md` says no host dependence found.

Part 2 (voice pass) is blocked. The Edit tool refuses `.ipynb` files, and NotebookEdit is denied in this session (don't-ask mode). I did not work around the denial with a script.

Remaining: reword the DuckDB notes in cells c004, c007, c010, c013, c016 and the text of c018 of `14-Data-Model.ipynb`. Keep the **Predict**, **Change** and **Check** labels inside sentences, and use the first person where it fits. Also repair two facts. In c007 and c013 the text says "the next cell", but the extra case runs in the same cell. Cell c001 ("How to run the examples") may also need a look. Then run the gate. The operator must allow NotebookEdit, or run this part with an agent that has it.
