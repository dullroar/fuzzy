---
id: 19-chapter-14
status: done
depends_on: [04-runner]
touches:
  - 14-Data-Model.ipynb
  - sql/chapters/14/*
  - exercises/cases/14/*
lane: none
gate: python3 exercises/run.py 14
requirements: [R1, R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T22:09:28Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Show the model from the live database

Describe the actual tables and views in DuckDB, including NormalizedCustomer, PotentialMatches, CustomerCountByState and PostalAbbreviations. Verify that the documented objects and columns exist.

Use the inventory for `14-Data-Model.ipynb`. Preserve the original Markdown narrative. Put editable DuckDB SQL and a predict/run/change/check prompt where a screenshot or static output carried the lesson. Keep other illustrations. Preserve each intended demonstration and translate its semantics, including errors that are part of the lesson. Run every cell with a fresh kernel and assert its lesson-specific results. Record each confirmed bug, its minimal reproduction and its regression case. Do not copy legacy connection strings or bulk notebook metadata into examples.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
