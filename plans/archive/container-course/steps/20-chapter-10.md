---
id: 20-chapter-10
status: done
depends_on: [02-container, 03-runner]
touches:
  - 10-The-Big-Score.ipynb
  - exercises/cases/10/*
  - sql/chapters/10/*
  - data/samples/10/*
  - exercises/original-text/10.tsv
lane: none
gate: python3 exercises/check_voice.py 10 && python3 exercises/container.py exec -- python3 exercises/run.py 10
requirements: [R1, R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-02T01:12:50Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Chapter 10: run in the container on its own data, and give the added text the author's voice

Chapter 10, *The Big Score*, notebook `10-The-Big-Score.ipynb`. Read `plans/container-course/voice.md` and `spec.md` R2 and R3 first.

Run this chapter in the container with `python3 exercises/container.py exec -- python3 exercises/run.py 10`.

## Change

Do the three parts in this order. Commit after each part.

1. **Container check.** Look at each code cell and each case in `exercises/cases/10/cases.json` for a thing that depends on the host: an absolute path, a home directory, the current date or time, a time zone, a locale, a network address, a file outside the repository. Repair each one so that the result is the same on any machine. If an example needs a file that does not exist, add a synthetic sample file in `data/samples/10/` with a `README.md` beside it (columns, where the example uses it). For each case that expects an error, compare the error text that the notebook shows the reader with the message in the container, and make them agree (`"error": "text"` in the case). Write `exercises/cases/10/container.md`: one table row for each finding (case ID, what depended on the host, the repair), or the line `No host dependence found.` and the date. A code cell or case that you change must be named there by its case ID.
2. **Voice pass.** Reword the paragraphs that plan `csv-duckdb` added (the predict, change and check prompts, the `**DuckDB:**` notes, the transitions) as `voice.md` says. `python3 exercises/check_voice.py 10` prints how many paragraphs are original and how many are added. Read three or four original paragraphs near each added one before you reword it. Do not change an original paragraph, a code cell, a case ID, a number or a result. If an added paragraph states a fact that is wrong, repair the fact and add a row to `exercises/cases/10/defects.md`.
3. **This chapter.** Check each query with `ORDER BY` for ties: rows that tie must have one order (add a tie-breaker column) or the case must be marked unordered.

## Do not change

- Original paragraphs, except where part 3 says so. Each such change needs a row in `exercises/original-text/10.tsv`.
- What a query teaches. `exercises/run.py`, `exercises/notebook.py`, `data/*.csv` (the six canonical files), other chapters.
- If a shared file has a defect that stops your gate, do not change it. Write the file, the failing input and the necessary change under "Resume notes", commit, and stop as blocked.

## Done when

- The gate passes: the voice check on the host and all cases and the notebook of chapter 10 in the container.

## Record

Write the gate command, the result and the date here when the gate passes. If you cannot finish, write what remains under "Resume notes".

## Resume notes

Part 1 done (commit "Chapter 10: container check record"): no host dependence; `exercises/cases/10/container.md` written. Part 3 done by test: all 57 cases pass on a copy of `data/` with the rows reversed, so no tie changes a result. No file change needed.

Part 2 (voice pass) NOT done. Blocked on a tool: the Edit tool refuses `.ipynb` files, and NotebookEdit was denied in this session (don't-ask mode). I did not work around the denial. The notebook is unchanged.

What remains: reword these added markdown cells in `10-The-Big-Score.ipynb` (cell ids): 817063ca, 5f739643, 5289e0da, 3b30d079, dc2a5dbf, 4f1d98f2, d170a856, e1da7bdd, 0af22d63, 94bdde3a, c20c434b, c158b54d, 268e8a7f, ac566b80, and the first-person pass on 44d90b06, 18 (eb43f7a5), b4465765, 9868c3ca, 0ac0c629, cc4706b7. Rules: `voice.md`. Keep the labels **Predict**, **Change**, **Check** inside sentences, and keep every number, code span and case ID. Then run the gate. Run this step again with NotebookEdit allowed, or edit the cells by hand.
