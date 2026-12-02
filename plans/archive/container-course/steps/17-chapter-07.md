---
id: 17-chapter-07
status: done
depends_on: [02-container, 03-runner]
touches:
  - 07-Dates-Dates-Dates.ipynb
  - exercises/cases/07/*
  - sql/chapters/07/*
  - data/samples/07/*
  - exercises/original-text/07.tsv
lane: none
gate: python3 exercises/check_voice.py 07 && python3 exercises/container.py exec -- python3 exercises/run.py 07
requirements: [R1, R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-02T01:12:02Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Chapter 07: run in the container on its own data, and give the added text the author's voice

Chapter 07, *Dates, Dates, Dates*, notebook `07-Dates-Dates-Dates.ipynb`. Read `plans/container-course/voice.md` and `spec.md` R2 and R3 first.

Run this chapter in the container with `python3 exercises/container.py exec -- python3 exercises/run.py 07`.

## Change

Do the three parts in this order. Commit after each part.

1. **Container check.** Look at each code cell and each case in `exercises/cases/07/cases.json` for a thing that depends on the host: an absolute path, a home directory, the current date or time, a time zone, a locale, a network address, a file outside the repository. Repair each one so that the result is the same on any machine. If an example needs a file that does not exist, add a synthetic sample file in `data/samples/07/` with a `README.md` beside it (columns, where the example uses it). For each case that expects an error, compare the error text that the notebook shows the reader with the message in the container, and make them agree (`"error": "text"` in the case). Write `exercises/cases/07/container.md`: one table row for each finding (case ID, what depended on the host, the repair), or the line `No host dependence found.` and the date. A code cell or case that you change must be named there by its case ID.
2. **Voice pass.** Reword the paragraphs that plan `csv-duckdb` added (the predict, change and check prompts, the `**DuckDB:**` notes, the transitions) as `voice.md` says. `python3 exercises/check_voice.py 07` prints how many paragraphs are original and how many are added. Read three or four original paragraphs near each added one before you reword it. Do not change an original paragraph, a code cell, a case ID, a number or a result. If an added paragraph states a fact that is wrong, repair the fact and add a row to `exercises/cases/07/defects.md`.
3. **This chapter.** Look for each use of the current date or the time zone. A result must not change with the day of the run: use a fixed reference date, as plan `csv-duckdb` did, and prove it with a case.

## Do not change

- Original paragraphs, except where part 3 says so. Each such change needs a row in `exercises/original-text/07.tsv`.
- What a query teaches. `exercises/run.py`, `exercises/notebook.py`, `data/*.csv` (the six canonical files), other chapters.
- If a shared file has a defect that stops your gate, do not change it. Write the file, the failing input and the necessary change under "Resume notes", commit, and stop as blocked.

## Done when

- The gate passes: the voice check on the host and all cases and the notebook of chapter 07 in the container.

## Record

Gate: `python3 exercises/check_voice.py 07 && python3 exercises/container.py exec -- python3 exercises/run.py 07`. Result: PASS (original 34, changed 0, added 18; all cases and the notebook pass in the container). Date: 2026-12-01.

Part 1: no host dependence found (`exercises/cases/07/container.md`). Part 2: 13 added paragraphs reworded. Part 3: `NB07-C022` and `NB07-C025` already use the fixed date 2023-07-27; no change needed.

## Resume notes

(none)
