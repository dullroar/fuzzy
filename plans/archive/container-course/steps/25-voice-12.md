---
id: 25-voice-12
status: done
depends_on: [22-chapter-12]
touches:
  - 12-Tying-It-All-Together.ipynb
  - exercises/cases/12/*
  - exercises/original-text/12.tsv
lane: none
gate: python3 exercises/check_voice_record.py 12 && python3 exercises/check_voice.py 12 && python3 exercises/container.py exec -- python3 exercises/run.py 12
agent: operator
requirements: [R3]
claimed_by: operator
claimed_at: "2026-12-02T01:31:24Z"
evidence: gate passed 2026-12-02 (operator step, driver-verified)
---
# Chapter 12: do the voice pass and record it

Chapter 12, *Tying It All Together*, notebook `12-Tying-It-All-Together.ipynb`. Step `22-chapter-12` did the container check of this chapter, but it did not do the voice pass (or did only a part of it). This step does it. Read `plans/container-course/voice.md` first. It has weak and better examples.

## Change

1. **Voice pass.** `python3 exercises/check_voice_record.py 12` tells you how many paragraphs of the notebook are not in the original book. These are the paragraphs that plan `csv-duckdb` added: the predict, change and check prompts, the `**DuckDB:**` notes and the transitions. Reword each one as `voice.md` says. Read three or four original paragraphs near it first, so that the new text sounds like the same writer. A paragraph that already sounds right can stay, with a reason. At least half must be reworded. Do not change an original paragraph, a code cell, a case ID, a code span, a number or a result. A notebook is JSON: change only the text of Markdown cells, and keep the file valid (the gate runs it).
2. **Record.** Write `exercises/cases/12/voice.md` with one table row for each added paragraph: `| First words | Disposition | Reason |`. "First words" is the first six words of the paragraph as it is now. "Disposition" is `reworded` or `kept`. A `kept` row needs a reason.

## Do not change

- Original paragraphs. What a query teaches. Shared files (`exercises/run.py`, `exercises/notebook.py`, `exercises/check_voice*.py`), `data/`, other chapters.
- If a shared file has a defect that stops your gate, do not change it. Write the file, the failing input and the necessary change under "Resume notes", commit, and stop as blocked.

## Done when

- The gate passes: the voice record, the voice check, and all cases and the notebook of chapter 12 in the container.

## Record

Write the gate command, the result and the date here when the gate passes. If you cannot finish, write what remains under "Resume notes".

## Resume notes

(none)
