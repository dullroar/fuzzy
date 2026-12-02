---
id: 17-chapter-12
status: done
depends_on: [04-runner]
touches:
  - 12-Tying-It-All-Together.ipynb
  - sql/chapters/12/*
  - exercises/cases/12/*
lane: none
gate: python3 exercises/run.py 12
requirements: [R1, R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T22:07:56Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Run the complete matching example

Follow an incoming row from import through normalization, candidate selection and score. Verify a known match, ambiguous case and unmatched row by ID.

Use the inventory for `12-Tying-It-All-Together.ipynb`. Preserve the original Markdown narrative. Put editable DuckDB SQL and a predict/run/change/check prompt where a screenshot or static output carried the lesson. Keep other illustrations. Preserve each intended demonstration and translate its semantics, including errors that are part of the lesson. Run every cell with a fresh kernel and assert its lesson-specific results. Record each confirmed bug, its minimal reproduction and its regression case. Do not copy legacy connection strings or bulk notebook metadata into examples.

## Resume notes

Done. `python3 exercises/run.py 12` passed on 2026-12-01 (36 cases, notebook from a fresh kernel). Defects are in `exercises/cases/12/defects.md`.
