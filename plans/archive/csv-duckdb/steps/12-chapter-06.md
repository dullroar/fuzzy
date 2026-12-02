---
id: 12-chapter-06
status: done
depends_on: [04-runner]
touches:
  - 06-Phone-Numbers.ipynb
  - sql/chapters/06/*
  - exercises/cases/06/*
lane: none
gate: python3 exercises/run.py 06
requirements: [R1, R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:56:38Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Compare telephone numbers

Keep raw identifiers as text. Exercise leading zeros, separators and extensions, and inspect a possible false match.

Use the inventory for `06-Phone-Numbers.ipynb`. Preserve the original Markdown narrative. Put editable DuckDB SQL and a predict/run/change/check prompt where a screenshot or static output carried the lesson. Keep other illustrations. Preserve each intended demonstration and translate its semantics, including errors that are part of the lesson. Run every cell with a fresh kernel and assert its lesson-specific results. Record each confirmed bug, its minimal reproduction and its regression case. Do not copy legacy connection strings or bulk notebook metadata into examples.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
