---
id: 11-chapter-01
status: done
depends_on: [02-container, 03-runner]
touches:
  - 01-A-SELECT-Review.ipynb
  - exercises/cases/01/*
  - sql/chapters/01/*
  - data/samples/01/*
  - exercises/original-text/01.tsv
lane: none
gate: python3 exercises/check_voice.py 01 && python3 exercises/container.py exec -- python3 exercises/run.py 01
requirements: [R1, R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-02T00:53:04Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Chapter 01: run in the container on its own data, and give the added text the author's voice

Chapter 01, *A SELECT Review*, notebook `01-A-SELECT-Review.ipynb`. Read `plans/container-course/voice.md` and `spec.md` R2 and R3 first.

Run this chapter in the container with `python3 exercises/container.py exec -- python3 exercises/run.py 01`.

## Change

Do the three parts in this order. Commit after each part.

1. **Container check.** Look at each code cell and each case in `exercises/cases/01/cases.json` for a thing that depends on the host: an absolute path, a home directory, the current date or time, a time zone, a locale, a network address, a file outside the repository. Repair each one so that the result is the same on any machine. If an example needs a file that does not exist, add a synthetic sample file in `data/samples/01/` with a `README.md` beside it (columns, where the example uses it). For each case that expects an error, compare the error text that the notebook shows the reader with the message in the container, and make them agree (`"error": "text"` in the case). Write `exercises/cases/01/container.md`: one table row for each finding (case ID, what depended on the host, the repair), or the line `No host dependence found.` and the date. A code cell or case that you change must be named there by its case ID.
2. **Voice pass.** Reword the paragraphs that plan `csv-duckdb` added (the predict, change and check prompts, the `**DuckDB:**` notes, the transitions) as `voice.md` says. `python3 exercises/check_voice.py 01` prints how many paragraphs are original and how many are added. Read three or four original paragraphs near each added one before you reword it. Do not change an original paragraph, a code cell, a case ID, a number or a result. If an added paragraph states a fact that is wrong, repair the fact and add a row to `exercises/cases/01/defects.md`.
3. **This chapter.** No extra work for this chapter.

## Do not change

- Original paragraphs, except where part 3 says so. Each such change needs a row in `exercises/original-text/01.tsv`.
- What a query teaches. `exercises/run.py`, `exercises/notebook.py`, `data/*.csv` (the six canonical files), other chapters.
- If a shared file has a defect that stops your gate, do not change it. Write the file, the failing input and the necessary change under "Resume notes", commit, and stop as blocked.

## Done when

- The gate passes: the voice check on the host and all cases and the notebook of chapter 01 in the container.

## Record

Write the gate command, the result and the date here when the gate passes. If you cannot finish, write what remains under "Resume notes".

## Resume notes

2026-12-01: Part 1 (container check) is done and committed. All 38 cases and the notebook pass in the container. `exercises/cases/01/container.md` says that no host dependence was found. Part 3 needs no work.

Part 2 (voice pass) is not done. `Edit` refuses `.ipynb` files, and `NotebookEdit` was denied in this mode. The notebook is unchanged. Blocked: the operator must allow `NotebookEdit` for `01-A-SELECT-Review.ipynb`, or run this part with an agent that has it.

Added paragraphs to reword, by cell id (keep the code spans, numbers and bold labels **Predict**, **Change**, **Check** in sentences):
- `cell-2` (the "About the SQL in this edition" note): start with "**DuckDB:**", first person.
- `cell-4` (the `LIMIT` with no `ORDER BY` prompt): turn the four numbered lines into one prose paragraph. Keep the heading line.
- `cell-9` (ties in the `ORDER BY`).
- `cell-12` (transition before `NB01-C005-FIX`).
- `cell-51` (`NULL` never equals `NULL` prompt): same shape as `cell-4`.
- `cell-54` (the `ANSI_NULLS` error note): start with "**DuckDB:**".
- `cell-59` (the `EXISTS` warning).

Do not change the facts: AZ has 9 customers and 3 are kept, 32 rows, 9 more rows, 34 rows, 29 rows, 3 nameless rows. No defects were found in the added text. Then run the gate.
