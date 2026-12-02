# Container check for chapter 08

I looked at each code cell of the notebook and each case in `cases.json`. No case uses an absolute path, a home directory, the date or time, a time zone, a locale or a network address. The chapter imports `data/import_customers.csv`, one of the six canonical files in the repository, and the sample file `exercises/cases/08/wizard_sample.csv`. Both are in the repository. Every invisible character of the chapter comes from `chr()` in the SQL, so the files hold only ASCII.

| Case ID | What depended on the host | Repair |
| --- | --- | --- |
| NB08-C001-B1-bytes | New case. The chapter imports a CSV file, and a copy into the container could change its bytes. | The case compares the byte count and the character count of `data/import_customers.csv` with the host file (1925 bytes). It passes in the container. The notebook cell that holds it also holds NB08-C001-B1, NB08-C001-B1-load and NB08-C001-B1-null. Those three cases are unchanged. Only the cell gained one `case(...)` call. |

Cases that expect an error:

| Case ID | Error text in the container | Agrees with the notebook? |
| --- | --- | --- |
| NB08-C038 | `Binder Error: Cannot combine types with different collation!` | Yes. The paragraph after the cell quotes `Cannot combine types with different collation!`. |
| NB08-C061-empty | `Conversion Error: invalid date field format: ""` | Yes. The paragraph says only that the query stops with an error, and the case expects `Conversion Error`. |

The sample file is in the repository, so no file is added to `data/samples/08/`.

All cases and the notebook pass in the container. 2026-12-01
