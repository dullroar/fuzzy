# Container check of chapter 07 (Dates, Dates, Dates)

Checked on 2026-12-01. I read each code cell and each case for an absolute path, a home directory, the clock, a time zone, a locale, a network address and a file outside the repository.

No host dependence found. 2026-12-01.

No code cell or case changed in this step, and no sample file was needed. The queries use inline `DATE` and `TIMESTAMP` literals. The two calendar-sensitive cases (`NB07-C022` and `NB07-C025`) use the fixed reference date 2023-07-27 and do not call the clock (see `defects.md`). The three cases that expect an error (`NB07-C014-cast`, `NB07-C028-cast` and one more with `out of range`) pass in the container with the stated error text. The notebook shows no saved error output for them, so no text needed to be made to agree.
