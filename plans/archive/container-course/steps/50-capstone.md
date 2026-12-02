---
id: 50-capstone
status: done
depends_on: [02-container, 03-runner]
touches:
  - data/capstone/*
  - exercises/course/capstone/*
  - Course/Lab-Files-For-Students/18a-Lab-Capstone.sql
  - Course/Lab-Solutions/18b-Lab-Capstone-Solutions.sql
lane: none
gate: python3 exercises/container.py exec -- python3 exercises/run.py --course capstone && python3 exercises/test_data.py
requirements: [R5]
claimed_by: claude sonnet
claimed_at: "2026-12-02T01:42:01Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Make the capstone lab: a new dirty list, a truth file and a checked solution

The capstone is the last week of the course. The student matches a new list against `crm.Customer` with a scoring query, as chapters 10 and 12 teach. Look at an existing section, `exercises/course/matching/`, for the layout of a course section.

## Change

- `data/capstone/incoming.csv`: about 40 synthetic rows with the columns of `data/incoming_customers.csv`. Make them from rows of `data/customers.csv` with the kinds of dirt that chapters 03 to 09 teach: a nickname or a swapped name, punctuation in a last name, a street abbreviation, a ZIP+4, a phone number in another format, an email address in another case or with spaces, an invisible character, a date in another format if the list has one. Include about 28 rows that are true matches, about 8 rows that match nobody, and about 4 rows that look like a customer but are a different one (same address, another person; or a parent and a child with one name). Use only invented values. No real person.
- `data/capstone/truth.csv`: `incoming_id`, `customer_id` (empty for no match), `kind` (`match`, `none`, `trap`) and a short `why`.
- `data/capstone/README.md`: the columns, how the list was made, and that `truth.csv` is the answer key.
- `Course/Lab-Files-For-Students/18a-Lab-Capstone.sql`: the task. Load the list, write a scoring query with weights, choose a threshold, list the matches. It gives the loading SQL and the shape of the result (`incoming_id`, `customer_id`, `score`). It does not give the weights or the answer, and it does not read `truth.csv`.
- `Course/Lab-Solutions/18b-Lab-Capstone-Solutions.sql`: a reference solution, with a comment that defends each weight.
- `exercises/course/capstone/cases.json` and the files that a course section has (`coverage.md`, `defects.md`, and a check of the files if the other sections have one). The cases prove: the list loads; the reference solution finds at least 26 of the true matches, reports no `none` row as a match and at most 1 `trap` row; a naive exact match on name finds fewer than half of the true matches (so the lab needs the fuzzy techniques). A case also reports found, missed and false counts for the reference solution, so the curriculum can cite them.

## Do not change

- The six canonical CSV files in `data/`. The other course sections. `exercises/run.py`.
- `Course/Lab-Files-For-Students.zip` (step `51-course-bundle` rebuilds it).

## Done when

- The gate passes in the container.

## Record

Write the gate command, the result and the date here when the gate passes. If you cannot finish, write what remains under "Resume notes".

Gate: `python3 exercises/container.py exec -- python3 exercises/run.py --course capstone && python3 exercises/test_data.py`
Result on 2026-12-01: pass. Section capstone: 19 cases ok in the container. `test_data.py` (run on the host, as the gate
chains it): data checks passed. Also `python3 exercises/course/capstone/check_files.py`: all checks passed.
Counts for the curriculum: the list has 41 rows (29 match, 8 none, 4 trap). The reference solution (threshold 85)
finds 29, misses 0, reports 0 false rows. The naive exact match on name finds 8 of 29.
The task said "about 28" true matches and "about 40" rows; the list has 29 and 41.

## Resume notes

(none)
