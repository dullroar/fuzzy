# Container check of chapter 02 (Function Junction)

Checked on 2026-12-01. I read each code cell and each case for an absolute path, a home directory, the clock, a time zone, a locale, a network address and a file outside the repository.

| Case ID | What depended on the host | Repair |
| --- | --- | --- |
| NB02-C039-now | `now()` gives a different value on each run. | Already repaired (defect H06): the case checks only the type and a lower bound. |
| NB02-C057 | `now()` gives a different value on each run. | Already repaired (defect H06): the case checks only the shape of the text. |
| NB02-C060, NB02-C063, NB02-C066, NB02-C069, NB02-C084 | The original queries called `GETDATE()`. | Already repaired (defect H06): the cases use fixed dates. |

No other host dependence found. No code cell or case changed in this step, and no sample file was needed. The cases that expect an error (`NB02-C033-plus`, `NB02-C046-cast`, `NB02-C107` and `NB02-C118`) match the message in the container, because the run compares the error text.
