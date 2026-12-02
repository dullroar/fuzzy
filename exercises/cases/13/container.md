# Container check of chapter 13 (Code Is Data, Too!)

Checked on 2026-12-01. I read each code cell and each case for an absolute path, a home directory, the clock, a time zone, a locale, a network address and a file outside the repository.

No host dependence found. 2026-12-01.

The example file paths (such as `/DDL/CRMDatabase/crm.NormalizedCustomer.View.sql`) are only text in `VALUES` lists, and no file is read. The XML and JSON examples use inline text. No sample file was needed. No generated SQL is written to a file, so no output path needed a repair.

Case `NB13-C031-error` is the only case that expects an error (a JSON error). The notebook does not print the error text. It shows the message that the container gives when the cell runs, so the text and the container agree.
