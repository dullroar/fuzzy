# Container check of chapter 09 (Orthogonal Data)

Checked on 2026-12-01. I read each code cell and each case for an absolute path, a home directory, the clock, a time zone, a locale, a network address and a file outside the repository.

| Case ID | What depended on the host | Repair |
| --- | --- | --- |
| NB09-C028-B1 | The example Windows path had a user folder with a user name (`student`). The path is only text in a `VALUES` list, and no file is read. | The user name is now `reader`, as in the book text (R7b). The suffixes do not change. |
| NB09-C028-B2 | The example Linux path had a home directory with a user name (`student`). The path is only text, and no file is read. | The home directory is now `/home/reader`, which exists in the container (R7b). The suffixes do not change. |

No other host dependence found. 2026-12-01.

No sample file was needed: the queries use inline `VALUES` rows and tables that the cases create. Case `NB09-C011-bad` is the only case that expects an error (`Could not convert string`). The notebook does not print the error text. It shows the message that the container gives when the cell runs, so the text and the container agree.
