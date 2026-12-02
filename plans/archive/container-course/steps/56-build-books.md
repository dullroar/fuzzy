---
id: 56-build-books
status: done
depends_on: [54-reader-docs, 55-voice-review]
touches:
  - fuzzy-data-matching-with-sql.pdf
  - fuzzy-data-matching-with-sql.epub
  - fuzzy-data-matching-with-sql-study-guides.pdf
  - fuzzy-data-matching-with-sql-study-guides.epub
  - curriculum.pdf
  - curriculum.epub
  - book/*
  - .gitattributes
lane: none
gate: python3 book/build.py --check
requirements: [R6]
claimed_by: claude sonnet
claimed_at: "2026-12-02T01:52:54Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Build and commit the six book files

All sources are final now. Build the PDF and the EPUB of the book, the study guides and the curriculum.

## Change

- Run `python3 book/build.py`. It writes the six files to the repository root. Commit them.
- All three documents exist now, so `--scratch` and `--check` skip nothing. Repair in `book/` what the checks find: a table that runs past the page, a missing font, a broken link, a guide that is not in the document. If the cause is in a notebook, a guide or the curriculum, do not change that file: write the file, the page and the defect under "Resume notes" and stop as blocked.
- `.gitattributes`: mark `*.pdf` and `*.epub` as binary.
- Write in the step record: the page count of each PDF and the size of each file.

## Do not change

- The notebooks, the guides, the curriculum, `docker/`.

## Done when

- The gate passes two times in a row (the second build gives the same result as the committed files).

## Record

Gate: `python3 book/build.py --check`. Result: ok, 3 documents built and checked; run twice with the same result. Date: 2026-12-01.

Repair in `book/render.py`: a link written as `<path with spaces>` (the curriculum lab link) was not rewritten. `LINK` now accepts it, and the path is decoded for the file test and encoded in the GitHub URL.

| File | Pages | Bytes |
|---|---|---|
| fuzzy-data-matching-with-sql.pdf | 335 | 1475644 |
| fuzzy-data-matching-with-sql.epub | - | 331736 |
| fuzzy-data-matching-with-sql-study-guides.pdf | 97 | 348789 |
| fuzzy-data-matching-with-sql-study-guides.epub | - | 96073 |
| curriculum.pdf | 8 | 53613 |
| curriculum.epub | - | 11624 |

## Resume notes

(none)
