---
id: 52-curriculum
status: done
depends_on: [31-guide-01, 32-guide-02, 33-guide-03, 34-guide-04, 35-guide-05, 36-guide-06, 37-guide-07, 38-guide-08, 39-guide-09, 40-guide-10, 41-guide-11, 42-guide-12, 43-guide-13, 44-guide-14, 50-capstone]
touches:
  - docs/curriculum.md
  - docs/README.md
lane: none
gate: python3 study-guides/check_guides.py --curriculum && python3 scripts/check_context.py
requirements: [R5]
claimed_by: claude sonnet
claimed_at: "2026-12-02T01:43:22Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Write the curriculum for self-study

Read `plans/container-course/curriculum-outline.md`. It gives the required sections, the 15 weeks and the rules. Read `plans/container-course/voice.md` (the last section).

## Change

- `docs/curriculum.md`: the curriculum. For each week, open the guide of that week and take the exercises from it. Open `Course/README.md` and the files in `Course/Lab-Files-For-Students/` to map each lab file to a week. The capstone section cites the found, missed and false counts of the reference solution from the capstone cases.
- Add front matter with a `gist` line and run `python3 scripts/build_context_indexes.py`, which updates `docs/README.md`.
- Give honest times. Count the cells and exercises of a week before you say how long it takes.

## Do not change

- The guides, the chapters, the labs.

## Done when

- The gate passes.

## Record

Write the gate command, the result and the date here when the gate passes. If you cannot finish, write what remains under "Resume notes".

## Resume notes

(none)
