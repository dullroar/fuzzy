---
id: 61-audit
status: done
depends_on: [60-verify]
touches:
  - plans/container-course/records/final-audit.md
lane: none
gate: test -s plans/container-course/records/final-audit.md && grep -q "^approved-on: " plans/container-course/records/final-audit.md
agent: operator
requirements: [R1, R2, R3, R4, R5, R6, R7]
claimed_by: operator
claimed_at: "2026-12-02T14:08:54Z"
evidence: gate passed 2026-12-02 (operator step, driver-verified)
---
# Operator: follow the reader path from a clean clone, and audit what the loop could not

The loop runs in a restricted shell with no terminal. This step repeats the audits that found real defects after the last plan. The driver starts no agent. The operator starts a capable agent with full tools, or does the work.

## Action

1. **Clean clone, container path.** Clone the plan branch to a temporary folder. Follow `docker/README.md` exactly as a new reader: build, start, run the first query in the DuckDB program by hand, open one notebook, change a CSV value, see the changed result, restore. Note each instruction that is wrong or unclear, and repair it.
2. **Clean clone, native path.** In a new virtual environment, follow `exercises/README.md`. Run `python3 exercises/test_load.py` and `python3 exercises/run.py 03`.
3. **Zip only.** Unzip `Course/Lab-Files-For-Students.zip` to an empty folder and do the first lab and the capstone start as its README says.
4. **Guides.** For three guides chosen from different parts of the book, do the trace by hand and compare with the guide; do each exercise in the container; compare with the answer file. A guide result that is not what the container gives is a defect.
5. **Semantics.** For 20 cases that a chapter step changed (listed in the `container.md` files), compare the lesson before and after: the lesson must be the same.
6. **Curriculum.** Follow week 0 and one other week as written. Check the time claim.
7. **Hygiene.** No personal path, secret, database file, build folder or log is tracked. The six book files are the only large binaries added.
8. Repair small defects on the plan branch and run the gate of step `60-verify` again. Return a large defect to its step.
9. Write `plans/container-course/records/final-audit.md`: the date, the result of each of the seven audits with counts, what was repaired, the open items for the owner, and a line `approved-on: <date>`.

## Done when

- The gate passes: the record exists and has the `approved-on:` line, and the gate of step `60-verify` passes after the last repair.

## Record

Write the gate command, the result and the date here when the gate passes. If you cannot finish, write what remains under "Resume notes".

## Resume notes

(none)
