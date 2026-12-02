# Container check for chapter 06

No host dependence found. 2026-12-01

I looked at each code cell of the notebook and each case in `cases.json`. No case uses an absolute path, a home directory, the date or time, a time zone, a locale, a network address or a file outside the repository. All data comes from the six canonical CSV files in `data/` and from inline `VALUES` lists, so no sample file is needed.

No case expects an error, so there is no error text to compare.

All cases and the notebook pass in the container.
