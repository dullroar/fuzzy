---
id: 16-chapter-11
status: done
depends_on: [04-runner]
touches:
  - 11-Data-Quality-Or-GIGO.ipynb
  - sql/chapters/11/*
  - exercises/cases/11/*
lane: none
gate: python3 exercises/run.py 11
requirements: [R1, R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T22:00:40Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Measure data quality

Compute the chapter’s quality measures on the CSVs. Add a malformed value to a disposable copy and check how the relevant metric changes.

Use the inventory for `11-Data-Quality-Or-GIGO.ipynb`. Preserve the original Markdown narrative. Put editable DuckDB SQL and a predict/run/change/check prompt where a screenshot or static output carried the lesson. Keep other illustrations. Preserve each intended demonstration and translate its semantics, including errors that are part of the lesson. Run every cell with a fresh kernel and assert its lesson-specific results. Record each confirmed bug, its minimal reproduction and its regression case. Do not copy legacy connection strings or bulk notebook metadata into examples.

## Resume notes

Done. `python3 exercises/run.py 11` passes (25 cases, then the notebook from a fresh kernel), 2026-12-01. Defects are in `exercises/cases/11/defects.md`.
