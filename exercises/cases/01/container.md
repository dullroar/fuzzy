# Container check for chapter 01

No host dependence found. 2026-12-01

I looked at each code cell of the notebook and each case in `cases.json`. No case uses an absolute path, a home directory, the date or time, a time zone, a locale, a network address or a file outside the repository. All data comes from the six canonical CSV files in `data/`, so no sample file is needed.

The one case that expects an error is `NB01-C058` (`SET ANSI_NULLS OFF;`). Its expected text, `syntax error at or near "OFF"`, is the message in the container. The text above the cell says only that the statement fails, so the notebook and the container agree.

All 38 cases and the notebook pass in the container.
