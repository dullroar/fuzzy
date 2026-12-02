---
id: 02-csv
status: done
depends_on: [01-inventory]
touches:
  - data/*
  - exercises/test_data.py
lane: none
gate: python3 exercises/test_data.py
requirements: [R2, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:40:27Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Put the teaching data in editable CSV files

Trace the synthetic customer master, incoming list, postal reference and candidate data through Setup, DDL, seed inserts and the existing import CSV. Preserve relationships and meaningful dirty values. Use one canonical CSV per input relation; derive computed tables from SQL. Document headers, key relationships, encoding, empty string versus NULL, and provenance in data/README.md. Keep leading zeros, Unicode, quoted commas and duplicate records. Do not bring in external personal data.

Compare legacy source counts, distinct keys, representative aggregates and matched/unmatched examples with the CSVs. Test round-trip parsing plus at least one ambiguous pair, one unmatched row and a duplicate. Use stable synthetic IDs for evidence. A fresh reader must be able to inspect and edit the files in a text editor.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
