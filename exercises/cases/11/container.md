# Container check for chapter 11 (Data Quality, or GIGO)

No host dependence found. 2026-12-01

Checked: each code cell and each case in `cases.json`. No case uses an absolute path, a home directory, a locale, a network address or a file outside `data/`. No case expects an error.

One case reads the clock: `NB11-C053` and `NB11-C053-check` build a backup table name with `strftime(now(), ...)`. The output changes each second. The cases check only the shape (a time stamp of 14 digits), so the result is the same on any machine and in any time zone. No change was needed.

All cases and the notebook pass in the container.
