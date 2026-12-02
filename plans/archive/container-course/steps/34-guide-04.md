---
id: 34-guide-04
status: done
depends_on: [04-guide-kit, 14-chapter-04]
touches:
  - study-guides/04-locations.md
  - study-guides/cases/04/*
  - study-guides/answers/04.md
lane: none
gate: python3 study-guides/check_guides.py 04 && python3 exercises/container.py exec -- python3 exercises/run.py --guide 04
requirements: [R4]
claimed_by: claude sonnet
claimed_at: "2026-12-02T01:17:05Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Write the study guide for chapter 04

Chapter 04, *Location, Location, Location*, notebook `04-Location-Location-Location.ipynb`. Core question: **Which part of an address names a place, and which part is only spelling?**

Read `plans/container-course/guide-template.md` (the eleven sections and the rules) and `plans/container-course/voice.md` (the last section is for guides). Then read the chapter and its cases in `exercises/cases/04/cases.json`.

## Change

- `study-guides/04-locations.md`: the guide, with the eleven sections of the template in order.
- `study-guides/cases/04/cases.json`: a case for each value in the trace table, each count in the comparison table, each exercise result and each claim in "Failure modes and boundaries". Case IDs start with `SG04-`. Use the case format of the chapter. An exercise that edits a CSV has a case that reads an edited copy: put the small edited file in `study-guides/cases/04/` and read it by its path from the repository root.
- `study-guides/answers/04.md`: one heading for each exercise and each self-check question, with the answer and the case ID that proves it.
- Write the trace first. Choose one pair of records by `id` that shows the chapter's problem clearly. Run each step of the trace in the container before you write its value: `python3 exercises/container.py exec -- python3 exercises/run.py --guide 04`.

## Do not change

- The chapter notebook, `exercises/`, `data/`. If you find a defect in the chapter, write it in `study-guides/cases/04/handoff.md` (case ID, what is wrong, the evidence) and continue.
- Do not put an answer in the guide.

## Done when

- The gate passes: the guide check on the host and all guide cases in the container.

## Record

Write the gate command, the result and the date here when the gate passes. If you cannot finish, write what remains under "Resume notes".

## Resume notes

(none)
