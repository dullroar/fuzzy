---
id: 51-course-bundle
status: done
depends_on: [10-chapter-00, 11-chapter-01, 12-chapter-02, 13-chapter-03, 14-chapter-04, 15-chapter-05, 16-chapter-06, 17-chapter-07, 18-chapter-08, 19-chapter-09, 20-chapter-10, 21-chapter-11, 22-chapter-12, 23-chapter-13, 24-chapter-14, 50-capstone, 25-voice-00, 25-voice-01, 25-voice-05, 25-voice-06, 25-voice-08, 25-voice-10, 25-voice-12, 25-voice-14]
touches:
  - Course/Lab-Files-For-Students.zip
  - Course/README.md
  - exercises/check_book.py
  - exercises/test_bundle.py
  - Course/Lab-Files-For-Students/README.md
lane: none
gate: python3 exercises/test_bundle.py && python3 exercises/check_book.py --static
requirements: [R7]
claimed_by: claude sonnet
claimed_at: "2026-12-02T01:45:07Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Make the student zip run on its own

Now a student with only `Course/Lab-Files-For-Students.zip` can not run the labs: they read `data/` and `sql/` from the repository. Make the zip self-contained (R7d).

## Change

- `exercises/check_book.py --rebuild-zip` makes the zip. Change it so that the zip holds: the student lab files; `data/` with the six canonical CSV files, `data/samples/` and `data/capstone/incoming.csv` and its README; `sql/setup/`; and a `README.md` (source: `Course/Lab-Files-For-Students/README.md`) that tells the student how to unzip, start DuckDB in the unzipped folder and run the first lab. The paths inside the zip keep the layout of the repository, so the relative paths in the labs work with the unzipped folder as the working directory.
- The zip must not hold: a file from `Course/Lab-Solutions/`, `data/capstone/truth.csv`, an answer file, or a case file. The member order and the times in the zip are fixed, so that a rebuild gives the same bytes.
- Change the archive check in `exercises/check_book.py` to the new rule: the zip equals a fresh rebuild; it holds each student lab; it holds none of the forbidden files.
- `exercises/test_bundle.py`: the gate. Unzip to a temporary folder. Run a container with only that folder mounted (not the repository): `python3 exercises/container.py` can not do that with `exec` as it is, so call Docker through the same image tag that `container.py build` prints, with the unzipped folder mounted at a new path and used as the working directory. In it, run the setup SQL and then the given queries of each student lab file with the DuckDB program. Each must run with no error, except a query that the lab marks as an intended error. Also prove that the forbidden files are absent.
- `Course/README.md`: say that the zip is self-contained, and how it relates to the container and to the curriculum.

## Do not change

- The lab files and solutions. `exercises/container.py`.

## Done when

- The gate passes.

## Record

Write the gate command, the result and the date here when the gate passes. If you cannot finish, write what remains under "Resume notes".

## Resume notes

(none)
