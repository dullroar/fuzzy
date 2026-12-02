---
id: 08-chapter-03
status: done
depends_on: [04-runner]
touches:
  - 03-Names-Names-Names.ipynb
  - sql/chapters/03/*
  - exercises/cases/03/*
lane: none
gate: python3 exercises/run.py 03
requirements: [R1, R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:53:56Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Match and split names

Use names with punctuation, whitespace and incomplete components. Show the ambiguous result alongside a straightforward match.

Use the inventory for `03-Names-Names-Names.ipynb`. Preserve the original Markdown narrative. Put editable DuckDB SQL and a predict/run/change/check prompt where a screenshot or static output carried the lesson. Keep other illustrations. Preserve each intended demonstration and translate its semantics, including errors that are part of the lesson. Run every cell with a fresh kernel and assert its lesson-specific results. Record each confirmed bug, its minimal reproduction and its regression case. Do not copy legacy connection strings or bulk notebook metadata into examples.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
