---
id: 44-guide-14
status: done
depends_on: [04-guide-kit, 24-chapter-14]
touches:
  - study-guides/14-data-model.md
  - study-guides/cases/14/*
  - study-guides/answers/14.md
lane: none
gate: python3 study-guides/check_guides.py 14 && python3 exercises/container.py exec -- python3 exercises/run.py --guide 14
requirements: [R4]
claimed_by: claude sonnet
claimed_at: "2026-12-02T01:40:35Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Write the study guide for chapter 14

Chapter 14, *Data Model*, notebook `14-Data-Model.ipynb`. Core question: **What in the model makes matching possible, and what makes it hard?**

Read `plans/container-course/guide-template.md` (the eleven sections and the rules) and `plans/container-course/voice.md` (the last section is for guides). Then read the chapter and its cases in `exercises/cases/14/cases.json`.

## Change

- `study-guides/14-data-model.md`: the guide, with the eleven sections of the template in order.
- `study-guides/cases/14/cases.json`: a case for each value in the trace table, each count in the comparison table, each exercise result and each claim in "Failure modes and boundaries". Case IDs start with `SG14-`. Use the case format of the chapter. An exercise that edits a CSV has a case that reads an edited copy: put the small edited file in `study-guides/cases/14/` and read it by its path from the repository root.
- `study-guides/answers/14.md`: one heading for each exercise and each self-check question, with the answer and the case ID that proves it.
- Write the trace first. Choose one pair of records by `id` that shows the chapter's problem clearly. Run each step of the trace in the container before you write its value: `python3 exercises/container.py exec -- python3 exercises/run.py --guide 14`.

## Do not change

- The chapter notebook, `exercises/`, `data/`. If you find a defect in the chapter, write it in `study-guides/cases/14/handoff.md` (case ID, what is wrong, the evidence) and continue.
- Do not put an answer in the guide.

## Done when

- The gate passes: the guide check on the host and all guide cases in the container.

## Record

Gate: `python3 study-guides/check_guides.py 14 && python3 exercises/container.py exec -- python3 exercises/run.py --guide 14`. Result: pass (guide check ok; 30 guide cases pass in the container). Date: 2026-12-01.

## Resume notes

(none)
