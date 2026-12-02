---
id: 18-chapter-13
status: done
depends_on: [04-runner]
touches:
  - 13-Code-Is-Data-Too.ipynb
  - sql/chapters/13/*
  - exercises/cases/13/*
lane: none
gate: python3 exercises/run.py 13
requirements: [R1, R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T22:08:14Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Run the code-as-data examples

Port the SQL generation and text/HTML examples. Inspect generated statements and execute their teaching subset only against a scratch database with known inputs.

Use the inventory for `13-Code-Is-Data-Too.ipynb`. Preserve the original Markdown narrative. Put editable DuckDB SQL and a predict/run/change/check prompt where a screenshot or static output carried the lesson. Keep other illustrations. Preserve each intended demonstration and translate its semantics, including errors that are part of the lesson. Run every cell with a fresh kernel and assert its lesson-specific results. Record each confirmed bug, its minimal reproduction and its regression case. Do not copy legacy connection strings or bulk notebook metadata into examples.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
