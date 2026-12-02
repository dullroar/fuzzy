# Container check for chapter 05

No host dependence found. 2026-12-01

I looked at each code cell of the notebook and each case in `cases.json`. No case uses an absolute path, a home directory, the date or time, a time zone, a locale, a network address or a file outside the repository. The data comes from the six canonical CSV files in `data/`. The synthetic addresses are written inside the SQL of the cases (`example.test` and similar names), so no sample file is needed.

No case expects an error, so there is no error text to compare.

All cases and the notebook pass in the container.
