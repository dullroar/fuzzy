---
id: 14-chapter-09
status: done
depends_on: [04-runner]
touches:
  - 09-Orthogonal-Data.ipynb
  - sql/chapters/09/*
  - exercises/cases/09/*
lane: none
gate: python3 exercises/run.py 09
requirements: [R1, R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T22:01:51Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Compare independent pieces of evidence

Vary one field while holding another fixed. Use a case in which two attributes disagree and verify the candidate set.

Use the inventory for `09-Orthogonal-Data.ipynb`. Preserve the original Markdown narrative. Put editable DuckDB SQL and a predict/run/change/check prompt where a screenshot or static output carried the lesson. Keep other illustrations. Preserve each intended demonstration and translate its semantics, including errors that are part of the lesson. Run every cell with a fresh kernel and assert its lesson-specific results. Record each confirmed bug, its minimal reproduction and its regression case. Do not copy legacy connection strings or bulk notebook metadata into examples.

## Resume notes

Done. `python3 exercises/run.py 09` passed on 2026-12-01 (33 cases, notebook from a fresh kernel). Defects are in `exercises/cases/09/defects.md`. No work remains.
