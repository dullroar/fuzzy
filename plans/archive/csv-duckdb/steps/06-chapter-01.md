---
id: 06-chapter-01
status: done
depends_on: [04-runner]
touches:
  - 01-A-SELECT-Review.ipynb
  - sql/chapters/01/*
  - exercises/cases/01/*
lane: none
gate: python3 exercises/run.py 01
requirements: [R1, R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:48:41Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Replay the SELECT review

Exercise projection, filtering, joins and ordering. Demonstrate why an unordered LIMIT cannot pick a reproducible first row.

Use the inventory for `01-A-SELECT-Review.ipynb`. Preserve the original Markdown narrative. Put editable DuckDB SQL and a predict/run/change/check prompt where a screenshot or static output carried the lesson. Keep other illustrations. Preserve each intended demonstration and translate its semantics, including errors that are part of the lesson. Run every cell with a fresh kernel and assert its lesson-specific results. Record each confirmed bug, its minimal reproduction and its regression case. Do not copy legacy connection strings or bulk notebook metadata into examples.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
