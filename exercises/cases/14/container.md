# Container check of chapter 14 (The Data "Model")

Checked on 2026-12-01. I read each code cell and each case for an absolute path, a home directory, the clock, a time zone, a locale, a network address and a file outside the repository.

No host dependence found. 2026-12-01.

No sample file was needed: every query reads the tables and views that the six canonical CSV files load, and the queries that list objects read `information_schema`. No case expects an error, so there is no error text to compare with the container.
