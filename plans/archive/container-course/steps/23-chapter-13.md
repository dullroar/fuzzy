---
id: 23-chapter-13
status: done
depends_on: [02-container, 03-runner]
touches:
  - 13-Code-Is-Data-Too.ipynb
  - exercises/cases/13/*
  - sql/chapters/13/*
  - data/samples/13/*
  - exercises/original-text/13.tsv
lane: none
gate: python3 exercises/check_voice.py 13 && python3 exercises/container.py exec -- python3 exercises/run.py 13
requirements: [R1, R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-02T01:14:17Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Chapter 13: run in the container on its own data, and give the added text the author's voice

Chapter 13, *Code Is Data Too*, notebook `13-Code-Is-Data-Too.ipynb`. Read `plans/container-course/voice.md` and `spec.md` R2 and R3 first.

Run this chapter in the container with `python3 exercises/container.py exec -- python3 exercises/run.py 13`.

## Change

Do the three parts in this order. Commit after each part.

1. **Container check.** Look at each code cell and each case in `exercises/cases/13/cases.json` for a thing that depends on the host: an absolute path, a home directory, the current date or time, a time zone, a locale, a network address, a file outside the repository. Repair each one so that the result is the same on any machine. If an example needs a file that does not exist, add a synthetic sample file in `data/samples/13/` with a `README.md` beside it (columns, where the example uses it). For each case that expects an error, compare the error text that the notebook shows the reader with the message in the container, and make them agree (`"error": "text"` in the case). Write `exercises/cases/13/container.md`: one table row for each finding (case ID, what depended on the host, the repair), or the line `No host dependence found.` and the date. A code cell or case that you change must be named there by its case ID.
2. **Voice pass.** Reword the paragraphs that plan `csv-duckdb` added (the predict, change and check prompts, the `**DuckDB:**` notes, the transitions) as `voice.md` says. `python3 exercises/check_voice.py 13` prints how many paragraphs are original and how many are added. Read three or four original paragraphs near each added one before you reword it. Do not change an original paragraph, a code cell, a case ID, a number or a result. If an added paragraph states a fact that is wrong, repair the fact and add a row to `exercises/cases/13/defects.md`.
3. **This chapter.** Generated SQL that the chapter writes to a file must go to the practice copy or a temporary folder, not to a host path.

## Do not change

- Original paragraphs, except where part 3 says so. Each such change needs a row in `exercises/original-text/13.tsv`.
- What a query teaches. `exercises/run.py`, `exercises/notebook.py`, `data/*.csv` (the six canonical files), other chapters.
- If a shared file has a defect that stops your gate, do not change it. Write the file, the failing input and the necessary change under "Resume notes", commit, and stop as blocked.

## Done when

- The gate passes: the voice check on the host and all cases and the notebook of chapter 13 in the container.

## Record

Gate: `python3 exercises/check_voice.py 13 && python3 exercises/container.py exec -- python3 exercises/run.py 13`
Result: PASS (voice: original 136, changed 0, added 28; container: all cases and notebook pass). 2026-12-01.
Container check: no host dependence found (`exercises/cases/13/container.md`). The chapter writes no file, so part 3 needed no change.

## Resume notes

(none)
