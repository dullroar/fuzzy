---
id: 24-verify
status: done
depends_on: [23-book]
touches:
  - exercises/verification.md
lane: none
gate: python3 exercises/check_inventory.py && python3 exercises/test_data.py && python3 exercises/test_load.py && python3 exercises/test_runner.py && python3 exercises/run.py --all && python3 exercises/check_book.py && python3 scripts/check_context.py
requirements: [R1, R2, R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T22:38:20Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Follow both reader paths from clean checkouts

Follow the documented CLI and notebook paths using only files from this repository. Run the documented setup and load/query checks on available Windows, macOS and Linux hosts. Record the OS and versions actually tested. Where a host is unavailable, mark it unverified and provide the same copyable smoke test for that host. Repeat the edited-CSV demonstration and restore the copy. Require --all to exercise every chapter, distinct course solution and inventory-owned bug case.

Review the notebook Markdown diffs against the baseline, confirm all instructional screenshots have a runnable replacement, reconcile the full defect list and record counts and representative results. Preserve photos and other illustrations with a different purpose. Record the independent CLI result, executed book result and any outstanding blocker.

Windows Sandbox can exercise a clean Windows CLI install. A Linux container can exercise the Linux commands even when its host runs Windows. Attribute each result to the OS where DuckDB actually ran.

## Resume notes

Record the last verified example and remaining work here if interrupted. Put the command, result and date in the step record.
