# CI evidence

Date: 2026-12-02. Workflow `exercises`, on branch `plan/container-course`, commit `732114a`. All four jobs passed. Each job ran the loader test, the runner test and `run.py --all` (33 units: 15 chapters, 4 course sections, 14 guides).

| System | Result | Runner image | Python | DuckDB package |
| --- | --- | --- | --- | --- |
| Linux (native) | pass | ubuntu-26.04 | 3.12.16 | 2.0.1 |
| macOS (native, arm64) | pass | macos-26-arm64 | 3.12.10 | 2.0.1 |
| Windows (native) | pass | windows-2025-vs2026 (Windows Server 2025) | 3.12.10 | 2.0.1 |
| Container (on Linux) | pass | ubuntu-26.04 | image pin | image pin |

The native jobs test the Python path and the notebooks. They do not install the `duckdb` command line program, so that program is verified only in the container and on the Linux host.

## Defects that CI found, and their repair

Three runs were necessary. The first two failed on Windows only.

1. `exercises/run.py` printed a path with `os.path.relpath`. On Windows that fails when the path is on another drive than the repository (the test uses a temporary folder). Repair: print the full path in that case (commit `d74b3af`).
2. Chapter 08, case `NB08-C001-B1-bytes`, counts the bytes of a CSV file. A Windows checkout changed LF to CRLF, so the count was 35 too high. Repair: `.gitattributes` has `*.csv -text`, so the CSV files are the same bytes on every system (commit `732114a`).

No test was changed or skipped to get a green run.

approved-on: 2026-12-02
