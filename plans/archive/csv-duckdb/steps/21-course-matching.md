---
id: 21-course-matching
status: done
depends_on: [08-chapter-03, 09-chapter-04, 10-chapter-07, 11-chapter-05, 12-chapter-06, 13-chapter-08, 14-chapter-09, 15-chapter-10, 16-chapter-11, 17-chapter-12]
touches:
  - Course/09-Data-Names.sql
  - Course/10-Data-Addresses.sql
  - Course/11-Data-Phone-Numbers.sql
  - Course/12-Data-Bad-Characters.sql
  - Course/13-Fuzzy-Data-Quality.sql
  - Course/14-Fuzzy-Orthogonal-Data.sql
  - Course/15-Fuzzy-Scoring.sql
  - Course/Lab-Files-For-Students/09a-Lab-Parsing-Names.sql
  - Course/Lab-Files-For-Students/10a-Lab-Parsing-Addresses.sql
  - Course/Lab-Files-For-Students/11a-Lab-Parsing-Phone-Numbers.sql
  - Course/Lab-Files-For-Students/12a-Lab-COLLATE.sql
  - Course/Lab-Files-For-Students/14a-Lab-Orthogonal-Data.sql
  - Course/Lab-Files-For-Students/15a-Lab-Scoring.sql
  - Course/Lab-Solutions/09b-Lab-Parsing-Names-Solutions.sql
  - Course/Lab-Solutions/10b-Lab-Parsing-Addresses-Solutions.sql
  - Course/Lab-Solutions/11b-Lab-Parsing-Phone-Numbers-Solutions.sql
  - Course/Lab-Solutions/12b-Lab-COLLATE-Solutions.sql
  - Course/Lab-Solutions/13a-Lab-Data-Quality.sql
  - Course/Lab-Solutions/14b-Lab-Orthogonal-Data-Solutions.sql
  - Course/Lab-Solutions/15b-Lab-Scoring-Solutions.sql
  - exercises/course/matching/*
lane: none
gate: python3 exercises/run.py --course matching
requirements: [R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T22:28:09Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Port the matching course labs

Names, addresses, phone, collation, quality, orthogonal data and scoring. Follow the inventory across Course, student prompts and solutions. Point repeated examples at their canonical DuckDB SQL. Port distinct lesson queries and fix reproduced defects. Keep the questions usable without revealing their answers. Give each prompt a checkable result and test its solution against fresh CSV input. Handle a dialect-specific feature by teaching the equivalent result and explaining the difference. Execute every in-scope solution; report covered inventory IDs.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
