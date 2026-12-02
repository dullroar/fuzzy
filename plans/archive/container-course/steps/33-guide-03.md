---
id: 33-guide-03
status: done
depends_on: [04-guide-kit, 13-chapter-03]
touches:
  - study-guides/03-names.md
  - study-guides/cases/03/*
  - study-guides/answers/03.md
lane: none
gate: python3 study-guides/check_guides.py 03 && python3 exercises/container.py exec -- python3 exercises/run.py --guide 03
requirements: [R4]
claimed_by: claude sonnet
claimed_at: "2026-12-02T01:17:54Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Write the study guide for chapter 03

Chapter 03, *Names, Names, Names*, notebook `03-Names-Names-Names.ipynb`. Core question: **When are two names the same person?**

Read `plans/container-course/guide-template.md` (the eleven sections and the rules) and `plans/container-course/voice.md` (the last section is for guides). Then read the chapter and its cases in `exercises/cases/03/cases.json`.

## Change

- `study-guides/03-names.md`: the guide, with the eleven sections of the template in order.
- `study-guides/cases/03/cases.json`: a case for each value in the trace table, each count in the comparison table, each exercise result and each claim in "Failure modes and boundaries". Case IDs start with `SG03-`. Use the case format of the chapter. An exercise that edits a CSV has a case that reads an edited copy: put the small edited file in `study-guides/cases/03/` and read it by its path from the repository root.
- `study-guides/answers/03.md`: one heading for each exercise and each self-check question, with the answer and the case ID that proves it.
- Write the trace first. Choose one pair of records by `id` that shows the chapter's problem clearly. Run each step of the trace in the container before you write its value: `python3 exercises/container.py exec -- python3 exercises/run.py --guide 03`.

## Do not change

- The chapter notebook, `exercises/`, `data/`. If you find a defect in the chapter, write it in `study-guides/cases/03/handoff.md` (case ID, what is wrong, the evidence) and continue.
- Do not put an answer in the guide.

## Done when

- The gate passes: the guide check on the host and all guide cases in the container.

## Record

Gate: `python3 study-guides/check_guides.py 03 && python3 exercises/container.py exec -- python3 exercises/run.py --guide 03`. Result: pass (guide check `ok`; 16 of 16 guide cases pass in the container). Date: 2026-12-01. Trace pair: `id` 427 and `id` 430. No chapter defect found, so there is no `handoff.md`.

## Resume notes

(none)
