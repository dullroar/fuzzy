---
id: 11-chapter-05
status: done
depends_on: [04-runner]
touches:
  - 05-Email.ipynb
  - sql/chapters/05/*
  - exercises/cases/05/*
lane: none
gate: python3 exercises/run.py 05
requirements: [R1, R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:55:14Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Compare email fields

Exercise case, missing components and whitespace with synthetic addresses. Show which variations the stated matching rule treats as equal.

Use the inventory for `05-Email.ipynb`. Preserve the original Markdown narrative. Put editable DuckDB SQL and a predict/run/change/check prompt where a screenshot or static output carried the lesson. Keep other illustrations. Preserve each intended demonstration and translate its semantics, including errors that are part of the lesson. Run every cell with a fresh kernel and assert its lesson-specific results. Record each confirmed bug, its minimal reproduction and its regression case. Do not copy legacy connection strings or bulk notebook metadata into examples.

## Resume notes

Done 2026-12-01. `python3 exercises/run.py 05` passes: 11 cases and a fresh-kernel run of `05-Email.ipynb`. Defects are in `exercises/cases/05/defects.md`. No work remains.
