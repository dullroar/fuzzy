---
id: 05-chapter-00
status: done
depends_on: [04-runner]
touches:
  - 00-Preface.ipynb
  - sql/chapters/00/*
  - exercises/cases/00/*
lane: none
gate: python3 exercises/run.py 00
requirements: [R1, R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:47:22Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Start the preface with a live customer query

Replace SQL connection and import-wizard instructions with one query over the reader’s CSVs. Show how to change an input, run it again and restore it. Keep the introductory conventions and author photograph.

Use the inventory for `00-Preface.ipynb`. Preserve the original Markdown narrative. Put editable DuckDB SQL and a predict/run/change/check prompt where a screenshot or static output carried the lesson. Keep other illustrations. Preserve each intended demonstration and translate its semantics, including errors that are part of the lesson. Run every cell with a fresh kernel and assert its lesson-specific results. Record each confirmed bug, its minimal reproduction and its regression case. Do not copy legacy connection strings or bulk notebook metadata into examples.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
