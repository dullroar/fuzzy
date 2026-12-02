---
id: 19-chapter-09
status: done
depends_on: [02-container, 03-runner]
touches:
  - 09-Orthogonal-Data.ipynb
  - exercises/cases/09/*
  - sql/chapters/09/*
  - data/samples/09/*
  - exercises/original-text/09.tsv
lane: none
gate: python3 exercises/check_voice.py 09 && python3 exercises/container.py exec -- python3 exercises/run.py 09
requirements: [R1, R2, R3, R7]
claimed_by: claude sonnet
claimed_at: "2026-12-02T01:12:58Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Chapter 09: run in the container on its own data, and give the added text the author's voice

Chapter 09, *Orthogonal Data*, notebook `09-Orthogonal-Data.ipynb`. Read `plans/container-course/voice.md` and `spec.md` R2 and R3 first.

Run this chapter in the container with `python3 exercises/container.py exec -- python3 exercises/run.py 09`.

## Change

Do the three parts in this order. Commit after each part.

1. **Container check.** Look at each code cell and each case in `exercises/cases/09/cases.json` for a thing that depends on the host: an absolute path, a home directory, the current date or time, a time zone, a locale, a network address, a file outside the repository. Repair each one so that the result is the same on any machine. If an example needs a file that does not exist, add a synthetic sample file in `data/samples/09/` with a `README.md` beside it (columns, where the example uses it). For each case that expects an error, compare the error text that the notebook shows the reader with the message in the container, and make them agree (`"error": "text"` in the case). Write `exercises/cases/09/container.md`: one table row for each finding (case ID, what depended on the host, the repair), or the line `No host dependence found.` and the date. A code cell or case that you change must be named there by its case ID.
2. **Voice pass.** Reword the paragraphs that plan `csv-duckdb` added (the predict, change and check prompts, the `**DuckDB:**` notes, the transitions) as `voice.md` says. `python3 exercises/check_voice.py 09` prints how many paragraphs are original and how many are added. Read three or four original paragraphs near each added one before you reword it. Do not change an original paragraph, a code cell, a case ID, a number or a result. If an added paragraph states a fact that is wrong, repair the fact and add a row to `exercises/cases/09/defects.md`.
3. **This chapter.** R7b: the chapter shows example paths with the name of a real person (a Linux home directory and a Windows `C:\\Users` folder). Replace the name with `reader` in both, so that the Linux path is a path that exists in the container. Record the change in `exercises/original-text/09.tsv` with the reason `R7b`. If a query uses the path, make it run in the container with a sample file under `data/samples/09/`.

## Do not change

- Original paragraphs, except where part 3 says so. Each such change needs a row in `exercises/original-text/09.tsv`.
- What a query teaches. `exercises/run.py`, `exercises/notebook.py`, `data/*.csv` (the six canonical files), other chapters.
- If a shared file has a defect that stops your gate, do not change it. Write the file, the failing input and the necessary change under "Resume notes", commit, and stop as blocked.

## Done when

- The gate passes: the voice check on the host and all cases and the notebook of chapter 09 in the container.

## Record

Gate: `python3 exercises/check_voice.py 09 && python3 exercises/container.py exec -- python3 exercises/run.py 09`. Result: PASS chapter 09 (voice check and all cases and the notebook in the container). Date: 2026-12-01.

Parts done: container check (`exercises/cases/09/container.md`), voice pass on 17 added paragraphs, R7b (the name `reader` in both example paths, two rows in `exercises/original-text/09.tsv`).

## Resume notes

(none)
