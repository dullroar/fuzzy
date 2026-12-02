# Chapter 00 container check

No host dependence found. (2026-12-01)

What was checked:

- Every case in `cases.json` is plain SQL over the CSV files in `data/`. No case uses an absolute path, a home directory, the current date or time, a time zone, a locale or a network address.
- The date cases (`NB00-C008-B3`, `NB00-C008-B4`, `NB00-C010`) use fixed date literals.
- The three error cases (`NB00-C008-B1`, `NB00-C005-B1-ERR`, `NB00-C010-ERR`) match the message that DuckDB gives in the container. The notebook prints that same message.
- The code cell that changes one customer (cell 5) works on a private copy of `data/` in a temporary directory and deletes it. It uses the relative path `data`, so it needs only the repository as working directory.
- Part 3 of step 25-voice-00 changed one code cell: the cell for case `NB00-C006` now calls `case("NB00-C006", caption="Our First Dataset")`, so the result table shows the caption that the restored sentence names. The caption is fixed text, so it adds no host dependence.
