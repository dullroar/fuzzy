---
id: 10-chapter-07
status: done
depends_on: [04-runner]
touches:
  - 07-Dates-Dates-Dates.ipynb
  - sql/chapters/07/*
  - exercises/cases/07/*
lane: none
gate: python3 exercises/run.py 07
requirements: [R1, R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:53:15Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Interpret ambiguous dates

Use explicit formats for ambiguous text and a reproducible reference date. Check failed parses and NULL behavior.

Use the inventory for `07-Dates-Dates-Dates.ipynb`. Preserve the original Markdown narrative. Put editable DuckDB SQL and a predict/run/change/check prompt where a screenshot or static output carried the lesson. Keep other illustrations. Preserve each intended demonstration and translate its semantics, including errors that are part of the lesson. Run every cell with a fresh kernel and assert its lesson-specific results. Record each confirmed bug, its minimal reproduction and its regression case. Do not copy legacy connection strings or bulk notebook metadata into examples.

## Resume notes

Done on 2026-12-01. `python3 exercises/run.py 07` passes: 21 cases and the notebook from a fresh kernel. Defects are in `exercises/cases/07/defects.md`. Nothing remains.
