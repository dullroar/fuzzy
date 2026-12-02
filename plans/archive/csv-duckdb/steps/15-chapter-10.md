---
id: 15-chapter-10
status: done
depends_on: [04-runner]
touches:
  - 10-The-Big-Score.ipynb
  - sql/chapters/10/*
  - exercises/cases/10/*
lane: none
gate: python3 exercises/run.py 10
requirements: [R1, R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T22:15:37Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Score candidate pairs

Explain the original component weights and threshold. Check an exact match, tie, near miss and duplicate. Have the reader vary a weight and predict a change in ranking.

Use the inventory for `10-The-Big-Score.ipynb`. Preserve the original Markdown narrative. Put editable DuckDB SQL and a predict/run/change/check prompt where a screenshot or static output carried the lesson. Keep other illustrations. Preserve each intended demonstration and translate its semantics, including errors that are part of the lesson. Run every cell with a fresh kernel and assert its lesson-specific results. Record each confirmed bug, its minimal reproduction and its regression case. Do not copy legacy connection strings or bulk notebook metadata into examples.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
