---
id: 42-guide-12
status: done
depends_on: [04-guide-kit, 22-chapter-12]
touches:
  - study-guides/12-pipeline.md
  - study-guides/cases/12/*
  - study-guides/answers/12.md
lane: none
gate: python3 study-guides/check_guides.py 12 && python3 exercises/container.py exec -- python3 exercises/run.py --guide 12
requirements: [R4]
claimed_by: claude sonnet
claimed_at: "2026-12-02T01:35:14Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Write the study guide for chapter 12

Chapter 12, *Tying It All Together*, notebook `12-Tying-It-All-Together.ipynb`. Core question: **Does the whole pipeline find the right pairs, and can you explain each one?**

Read `plans/container-course/guide-template.md` (the eleven sections and the rules) and `plans/container-course/voice.md` (the last section is for guides). Then read the chapter and its cases in `exercises/cases/12/cases.json`.

## Change

- `study-guides/12-pipeline.md`: the guide, with the eleven sections of the template in order.
- `study-guides/cases/12/cases.json`: a case for each value in the trace table, each count in the comparison table, each exercise result and each claim in "Failure modes and boundaries". Case IDs start with `SG12-`. Use the case format of the chapter. An exercise that edits a CSV has a case that reads an edited copy: put the small edited file in `study-guides/cases/12/` and read it by its path from the repository root.
- `study-guides/answers/12.md`: one heading for each exercise and each self-check question, with the answer and the case ID that proves it.
- Write the trace first. Choose one pair of records by `id` that shows the chapter's problem clearly. Run each step of the trace in the container before you write its value: `python3 exercises/container.py exec -- python3 exercises/run.py --guide 12`.

## Do not change

- The chapter notebook, `exercises/`, `data/`. If you find a defect in the chapter, write it in `study-guides/cases/12/handoff.md` (case ID, what is wrong, the evidence) and continue.
- Do not put an answer in the guide.

## Done when

- The gate passes: the guide check on the host and all guide cases in the container.

## Record

Write the gate command, the result and the date here when the gate passes. If you cannot finish, write what remains under "Resume notes".

## Resume notes

(none)
