---
id: 10-chapter-00
status: done
depends_on: [02-container, 03-runner]
touches:
  - 00-Preface.ipynb
  - exercises/cases/00/*
  - sql/chapters/00/*
  - data/samples/00/*
  - exercises/original-text/00.tsv
lane: none
gate: python3 exercises/check_voice.py 00 && python3 exercises/container.py exec -- python3 exercises/run.py 00
requirements: [R1, R2, R3, R7]
claimed_by: claude sonnet
claimed_at: "2026-12-02T00:52:54Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Chapter 00: run in the container on its own data, and give the added text the author's voice

Chapter 00, *Preface*, notebook `00-Preface.ipynb`. Read `plans/container-course/voice.md` and `spec.md` R2 and R3 first.

Run this chapter in the container with `python3 exercises/container.py exec -- python3 exercises/run.py 00`.

## Change

Do the three parts in this order. Commit after each part.

1. **Container check.** Look at each code cell and each case in `exercises/cases/00/cases.json` for a thing that depends on the host: an absolute path, a home directory, the current date or time, a time zone, a locale, a network address, a file outside the repository. Repair each one so that the result is the same on any machine. If an example needs a file that does not exist, add a synthetic sample file in `data/samples/00/` with a `README.md` beside it (columns, where the example uses it). For each case that expects an error, compare the error text that the notebook shows the reader with the message in the container, and make them agree (`"error": "text"` in the case). Write `exercises/cases/00/container.md`: one table row for each finding (case ID, what depended on the host, the repair), or the line `No host dependence found.` and the date. A code cell or case that you change must be named there by its case ID.
2. **Voice pass.** Reword the paragraphs that plan `csv-duckdb` added (the predict, change and check prompts, the `**DuckDB:**` notes, the transitions) as `voice.md` says. `python3 exercises/check_voice.py 00` prints how many paragraphs are original and how many are added. Read three or four original paragraphs near each added one before you reword it. Do not change an original paragraph, a code cell, a case ID, a number or a result. If an added paragraph states a fact that is wrong, repair the fact and add a row to `exercises/cases/00/defects.md`.
3. **This chapter.** R7a: put the sentence back at its original place: `There is also a caption on the results table, "Our First Dataset."` Make the result table that it describes show that caption (use the `caption` argument that step `03-runner` added to `case()`). Remove the row for this sentence from `exercises/original-text/00.tsv`, because the text is original again.

## Do not change

- Original paragraphs, except where part 3 says so. Each such change needs a row in `exercises/original-text/00.tsv`.
- What a query teaches. `exercises/run.py`, `exercises/notebook.py`, `data/*.csv` (the six canonical files), other chapters.
- If a shared file has a defect that stops your gate, do not change it. Write the file, the failing input and the necessary change under "Resume notes", commit, and stop as blocked.

## Done when

- The gate passes: the voice check on the host and all cases and the notebook of chapter 00 in the container.

## Record

Write the gate command, the result and the date here when the gate passes. If you cannot finish, write what remains under "Resume notes".

## Resume notes

Part 1 (container check) is done and committed: `exercises/cases/00/container.md` says no host dependence found.

Blocked on parts 2 and 3. Both change `00-Preface.ipynb`. The Edit tool refuses `.ipynb` files, and NotebookEdit was denied (don't-ask mode). I did not work around the denial with a script.

Remaining:
- Part 2: reword the added paragraphs (cells `223f84db`, `31e41f65`, `1c9ec8f0`, tail of `45178bbd`, tail of `41298d11`, `efa79c81`, last line of `3fc47e7c`, `7c49238b`, `d0f9e80d`, `d3f3d169`) as `voice.md` says. Keep the code spans and the facts.
- Part 3: put the sentence `There is also a caption on the results table, "Our First Dataset."` at the end of cell `52828b78`. Change the cell `386f5d87` to `case("NB00-C006", caption="Our First Dataset")`. Remove from `exercises/original-text/00.tsv` any row for this sentence (none found now), and check `check_voice.py 00` still passes.
- Then run the gate.
