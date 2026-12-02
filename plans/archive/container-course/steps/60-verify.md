---
id: 60-verify
status: done
depends_on: [51-course-bundle, 57-print-review, 59-ci-evidence]
touches:
  - exercises/verification.md
  - docs/changes-to-original-text.md
  - docs/README.md
lane: none
gate: python3 exercises/check_inventory.py && python3 exercises/test_data.py && python3 exercises/test_load.py && python3 exercises/test_runner.py && python3 exercises/test_check_voice.py && python3 exercises/check_voice.py --all && python3 study-guides/test_check_guides.py && python3 study-guides/check_guides.py --all && python3 study-guides/check_guides.py --curriculum && python3 exercises/test_container.py && python3 exercises/container.py exec -- python3 exercises/run.py --all && python3 exercises/test_bundle.py && python3 exercises/check_ci.py && python3 exercises/check_book.py && python3 book/build.py --check && python3 scripts/check_context.py
requirements: [R1, R2, R3, R4, R5, R6, R7]
claimed_by: claude sonnet
claimed_at: "2026-12-02T13:41:26Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Run everything together and write the verification record

## Change

- Run each command of the gate, in order, and note the result line of each.
- `docs/changes-to-original-text.md` (R7f): one table for the author, made from `exercises/original-text/*.tsv`. For each changed or removed original paragraph: the chapter, the first words of the original, what it is now (or "removed"), the class and the reason. Group by chapter. Start with the counts: original paragraphs, changed, removed. Say how to see a change (`git diff 6a497f1 -- <notebook>`). Add front matter with a `gist` line and run `python3 scripts/build_context_indexes.py`.
- `exercises/verification.md`: add a section for this plan. Keep the sections that are there. Record:
  - the container: base image, DuckDB program and package versions, the user, the result of `run.py --all` in it (count of units and of cases);
  - each chapter: the count of findings in `exercises/cases/NN/container.md`, the count of sample files, and the count of added paragraphs that the voice pass reworded;
  - the guides: 14 guides, the count of guide cases, and each `study-guides/cases/NN/handoff.md` that exists with what became of it (repaired, or open with the reason);
  - the capstone: found, missed and false counts of the reference solution;
  - the six book files: page count and size;
  - the systems: take the Linux, macOS and Windows results from `plans/container-course/records/ci-evidence.md`. Replace the old "Unverified" rows only with what that record says;
  - the three operator records and their `approved-on` dates;
  - what is still open.
- Do not claim a thing that you did not run. If a command of the gate fails, find the step that owns the file, write the defect under "Resume notes" and stop as blocked.

## Do not change

- Any file that a check reads. This step records. It does not repair.

## Done when

- The gate passes from a clean worktree.

## Record

Write the gate command, the result and the date here when the gate passes. If you cannot finish, write what remains under "Resume notes".

## Resume notes

(none)
