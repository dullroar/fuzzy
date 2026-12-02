---
id: 15-chapter-05
status: done
depends_on: [02-container, 03-runner]
touches:
  - 05-Email.ipynb
  - exercises/cases/05/*
  - sql/chapters/05/*
  - data/samples/05/*
  - exercises/original-text/05.tsv
lane: none
gate: python3 exercises/check_voice.py 05 && python3 exercises/container.py exec -- python3 exercises/run.py 05
requirements: [R1, R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-02T01:10:51Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Chapter 05: run in the container on its own data, and give the added text the author's voice

Chapter 05, *Email*, notebook `05-Email.ipynb`. Read `plans/container-course/voice.md` and `spec.md` R2 and R3 first.

Run this chapter in the container with `python3 exercises/container.py exec -- python3 exercises/run.py 05`.

## Change

Do the three parts in this order. Commit after each part.

1. **Container check.** Look at each code cell and each case in `exercises/cases/05/cases.json` for a thing that depends on the host: an absolute path, a home directory, the current date or time, a time zone, a locale, a network address, a file outside the repository. Repair each one so that the result is the same on any machine. If an example needs a file that does not exist, add a synthetic sample file in `data/samples/05/` with a `README.md` beside it (columns, where the example uses it). For each case that expects an error, compare the error text that the notebook shows the reader with the message in the container, and make them agree (`"error": "text"` in the case). Write `exercises/cases/05/container.md`: one table row for each finding (case ID, what depended on the host, the repair), or the line `No host dependence found.` and the date. A code cell or case that you change must be named there by its case ID.
2. **Voice pass.** Reword the paragraphs that plan `csv-duckdb` added (the predict, change and check prompts, the `**DuckDB:**` notes, the transitions) as `voice.md` says. `python3 exercises/check_voice.py 05` prints how many paragraphs are original and how many are added. Read three or four original paragraphs near each added one before you reword it. Do not change an original paragraph, a code cell, a case ID, a number or a result. If an added paragraph states a fact that is wrong, repair the fact and add a row to `exercises/cases/05/defects.md`.
3. **This chapter.** No extra work for this chapter.

## Do not change

- Original paragraphs, except where part 3 says so. Each such change needs a row in `exercises/original-text/05.tsv`.
- What a query teaches. `exercises/run.py`, `exercises/notebook.py`, `data/*.csv` (the six canonical files), other chapters.
- If a shared file has a defect that stops your gate, do not change it. Write the file, the failing input and the necessary change under "Resume notes", commit, and stop as blocked.

## Done when

- The gate passes: the voice check on the host and all cases and the notebook of chapter 05 in the container.

## Record

Write the gate command, the result and the date here when the gate passes. If you cannot finish, write what remains under "Resume notes".

## Resume notes

Part 1 done and committed: `exercises/cases/05/container.md` (no host dependence found). The gate passes now.

Part 2 (voice pass) is NOT done. Blocked: the `Edit` tool refuses `.ipynb` files, and `NotebookEdit` was denied in this run (don't-ask mode). I did not use a shell script to write the notebook.

To finish: reword these added markdown cells of `05-Email.ipynb` (ids c04, c06, c09, c11, c14, c17, c19, c21, c24, c26) as `voice.md` says. Keep the labels **Predict**, **Change**, **Check** in bold inside full sentences. Do not change any fact, code span or number. Run the gate again. Part 3 needs no work. No defect found in the added text.
