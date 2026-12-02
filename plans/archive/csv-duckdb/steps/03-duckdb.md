---
id: 03-duckdb
status: done
depends_on: [02-csv]
touches:
  - sql/setup/*
  - exercises/test_load.py
  - exercises/env/*
  - exercises/README.md
  - requirements.txt
lane: none
gate: python3 exercises/test_load.py
requirements: [R2, R3]
claimed_by: claude sonnet
claimed_at: "2026-12-01T21:42:23Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Load the CSVs in DuckDB on a fresh machine

From the repo root load the canonical CSVs into a fresh in-memory DuckDB database with relative paths and explicit types for identifiers, dates and blanks. Implement the schemas and derived views shared by the numbered notebooks, including NormalizedCustomer, PotentialMatches and CustomerCountByState as needed. Keep SQL readable and executable with the DuckDB CLI and the Python binding. Document exact setup commands for Windows, macOS and Linux, minimal compatible dependencies, the working directory and a query the reader can run immediately. The legacy requirements file is an environment freeze; preserve the dependencies needed to render the original Jupyter Book.

Test fresh load and repeat load or fresh reconnect. Query a known count, join and unmatched ID. Copy the CSVs to a temporary path containing spaces, change one value, reconnect and assert the expected difference. Compare the CLI result and notebook binding result on the same SQL. Installation can need a network. Normal exercises must run locally with no DSN, server, container or credential.

Keep the direct DuckDB quick start. If you add a sandbox walkthrough, document how to launch it, make the CSV copy visible and run the same edited-row query. Put any needed launch files in `exercises/env/`.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
