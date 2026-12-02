# The baseline snapshot

This folder is the original text of the book *Fuzzy Data Matching with SQL*, as it was before the
DuckDB edition. It is kept so that the checks can prove what the edition changed. It is not reader
material: nothing here is a lesson, and nothing here runs.

`exercises/baseline.py` is the only reader. The checks `check_inventory.py`, `test_data.py`,
`check_voice.py`, `check_voice_record.py` and `check_book.py` call it.

| File | What it is |
| --- | --- |
| `files.txt` | The full list of files of the original tree, one path per line. Only the names are kept. |
| `_toc.yml` | The original table of contents, with the 15 chapters in reading order. |
| `notebooks/NN-*.ipynb` | The 15 original notebooks, reduced to what the checks read: cell type, cell source, and the names of attachments. Outputs, cell metadata and attachment data are left out. |
| `lab-files-zip-members.txt` | The member names of the original `Course/Lab-Files-For-Students.zip`. |
| `00-Setup-Scripts.sql` | The original course setup script (`Course/00-Setup-Scripts.sql`), the source of the legacy seed rows. |

No file under `Setup/Docker/` is kept, only its name in `files.txt`. The snapshot holds no password,
token or connection string.

One edit was made to the original text: a person's user name in two example paths of chapter 09 (a Windows
and a Linux path) is replaced by `<name>`. The two rows of `exercises/original-text/09.tsv` hold the SHA-256 of
the paragraphs with that placeholder.

Do not edit these files to make a check pass. They are a record of the original text.
