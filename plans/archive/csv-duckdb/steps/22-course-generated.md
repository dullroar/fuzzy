---
id: 22-course-generated
status: done
depends_on: [18-chapter-13]
touches:
  - Course/16-Code-XML.sql
  - Course/17-Code-SQL-Generating-SQL.sql
  - Course/17a-Code-Generated-CREATEs.sql
  - Course/17b-Code-Generated-SELECTs-For-Generating-INSERTs.sql
  - Course/17c-Code-Generated-INSERTs.sql
  - Course/Lab-Files-For-Students/16a-Lab-JSON.sql
  - Course/Lab-Files-For-Students/17d-Lab-Generating SQL.sql
  - Course/Lab-Solutions/16b-Lab-JSON-Solutions.sql
  - Course/Lab-Solutions/17e-Lab-Generating SQL Solutions.sql
  - exercises/course/generated/*
lane: none
gate: python3 exercises/run.py --course generated
requirements: [R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T22:19:34Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Port the generated course labs

XML/JSON and generated SQL. Follow the inventory across Course, student prompts and solutions. Point repeated examples at their canonical DuckDB SQL. Port distinct lesson queries and fix reproduced defects. Keep the questions usable without revealing their answers. Give each prompt a checkable result and test its solution against fresh CSV input. Handle a dialect-specific feature by teaching the equivalent result and explaining the difference. Execute every in-scope solution; report covered inventory IDs.

## Resume notes

Done 2026-12-01. All nine in-scope files are ported. Inventory IDs covered: the nine `FILE:` IDs for
`Course/16`, `17`, `17a`, `17b`, `17c`, `16a`, `17d`, `16b` and `17e` (see `exercises/course/generated/coverage.md`).
Evidence:

- `python3 exercises/run.py --course generated`: PASS, 32 cases.
- `python3 exercises/course/generated/check_files.py`: all checks passed (each file runs from empty state, case SQL is in its file,
  files 17a to 17c equal the generator output, solutions change with a new JSON text, a changed column name and an edited CSV).
- `python3 exercises/check_inventory.py`: OK. `python3 scripts/check_context.py`: ok.

Defects and dialect differences are in `exercises/course/generated/defects.md`. The `ZIP:` copies are owned by 23-book.
