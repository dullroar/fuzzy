---
id: 20-course-review
status: done
depends_on: [05-chapter-00, 06-chapter-01, 07-chapter-02]
touches:
  - Course/00-Setup-Scripts.sql
  - Course/01-Review-SELECT.sql
  - Course/02-Review-JOIN.sql
  - Course/03-Review-CASE.sql
  - Course/04-Review-CTEs.sql
  - Course/05-Review-SQL-Functions-Aggregate.sql
  - Course/06-Review-SQL-Functions-Dates.sql
  - Course/07-Review-SQL-Functions-Strings.sql
  - Course/08-Review-SQL-Functions-System.sql
  - Course/Lab-Files-For-Students/00-Setup-Scripts.sql
  - Course/Lab-Files-For-Students/02a-Lab-SELECT-and-CTEs.sql
  - Course/Lab-Files-For-Students/04a-Lab-CASE-and-JOIN-.sql
  - Course/Lab-Files-For-Students/08a-Lab-SQL-Functions.sql
  - Course/Lab-Solutions/02b-Lab-SELECT-and-CTEs-Solutions.sql
  - Course/Lab-Solutions/04b-Lab-CASE-and-JOIN-Solutions.sql
  - Course/Lab-Solutions/08b-Lab-SQL-Functions-Solutions.sql
  - exercises/course/review/*
lane: none
gate: python3 exercises/run.py --course review
requirements: [R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T22:15:25Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Port the review course labs

Setup and SELECT, JOIN, CASE, CTE, aggregate, date, string and system-function exercises. Follow the inventory across Course, student prompts and solutions. Point repeated examples at their canonical DuckDB SQL. Port distinct lesson queries and fix reproduced defects. Keep the questions usable without revealing their answers. Give each prompt a checkable result and test its solution against fresh CSV input. Handle a dialect-specific feature by teaching the equivalent result and explaining the difference. Execute every in-scope solution; report covered inventory IDs.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
