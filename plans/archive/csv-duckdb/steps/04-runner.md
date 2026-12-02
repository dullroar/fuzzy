---
id: 04-runner
status: done
depends_on: [03-duckdb]
touches:
  - exercises/run.py
  - exercises/test_runner.py
  - exercises/README.md
  - exercises/notebook.py
lane: none
gate: python3 exercises/test_runner.py
requirements: [R1, R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:45:27Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Execute the same lesson SQL in a notebook and a terminal

Define one interface for a chapter case, its inventory ID, the SQL a reader can edit, and expected rows or properties. Store the canonical SQL once and show it at its teaching point in the notebook. Provide `python3 exercises/run.py CHAPTER`, `--all` and `--course SECTION`. For a chapter, execute the actual SQL and the entire notebook from a fresh kernel, independent of saved outputs. Case IDs must prove the expected examples ran. Give a helpful failure for missing cases, SQL errors and wrong results. Run notebooks and write outputs in scratch space.

Exercise the runner with a small fixture containing a known match and a near miss. Test ties, NULL values, expected errors and a deliberately incorrect score. Make missing coverage, a stale output with broken SQL and an unexpected cell error each fail. Document how to run a single case by hand against a changed CSV.

## Resume notes

Done 2026-12-01. `python3 exercises/test_runner.py` passes (fixture: match, near miss, ties, NULL, expected error, wrong score, missing case, stale output with broken SQL, cell error, edited CSV). Interface: `exercises/notebook.py` (cases.json format, `start()`, `case()`); runner: `exercises/run.py`. Chapter steps add `exercises/cases/NN/cases.json`.
