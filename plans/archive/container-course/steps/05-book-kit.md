---
id: 05-book-kit
status: done
depends_on: [02-container]
touches:
  - book/*
  - docker/*
lane: none
gate: python3 book/test_build.py && python3 book/build.py --scratch
requirements: [R6]
claimed_by: claude sonnet
claimed_at: "2026-12-02T01:09:47Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Make the tool that builds the PDF and EPUB files

Read `spec.md` R6. The model is one build script that makes each document two times: a PDF with pandoc and WeasyPrint, and an EPUB with pandoc.

## Change

- `book/build.py`, with a `Run me when:` line. It runs on the host with the standard library only, and does the real work in the `book` target through `exercises/container.py exec --target book --out DIR`.
  - Documents: `book` (the 15 notebooks in the order of `_toc.yml`, with `index.md` as the front page), `study-guides` (`study-guides/README.md`, then the guides in chapter order), `curriculum` (`docs/curriculum.md`). A document whose sources do not exist yet is skipped with a printed line, except with `--check`, where a missing document fails.
  - For the book: run each notebook from a fresh kernel in the container, with the saved outputs cleared. Turn each notebook into Markdown with its results (a result table as a table, an expected error as the error text that the reader sees, an image as an image). An unexpected cell error fails the build.
  - Output names: `fuzzy-data-matching-with-sql.pdf` and `.epub`, `fuzzy-data-matching-with-sql-study-guides.pdf` and `.epub`, `curriculum.pdf` and `.epub`.
  - `build.py` (no option): build all documents and write the six files to the repository root.
  - `build.py --scratch`: build in a temporary folder and run the checks below on the result. Change nothing in the repository.
  - `build.py --check`: build in a temporary folder and compare with the six committed files. PDF: same page count and same text (extract it in the container). EPUB: same member list and same text of each content member. Fail on a stale or missing file.
  - Make the build repeatable: a fixed date from `book/metadata.yaml`, no build time in the files.
- Checks that `--scratch` and `--check` run on each built document:
  1. Each chapter or guide title is there, in order, one time as a top heading.
  2. No text of an unexpected error (for example `Traceback (most recent call last)`), and no empty result where the notebook shows rows.
  3. PDF: fonts are embedded; no text or table runs past the page box (check the position of the text on each page); a wide result table is scaled or wrapped, not cut.
  4. EPUB: it is a valid zip with the `mimetype` member first; each image and style sheet that it names is inside it.
  5. Each relative link to a file of the repository that is not in the document is a link to the repository on GitHub, not a broken local link.
- `book/book.css`, `book/metadata.yaml` (title, author, the license and copyright text exactly as `_config.yml` and `LICENSE` give them, the fixed date), and what the build needs.
- `book/test_build.py`: unit tests for the parts that need no container (order of documents from `_toc.yml`, output names, the comparison functions on small fixtures, the missing-document rule).
- `docker/Dockerfile` and its pinned files: add what the `book` target needs (pandoc, WeasyPrint, fonts, a PDF text tool). Run `python3 exercises/test_container.py` after a change to `docker/`; it must still pass.

## Do not change

- The notebooks. `_config.yml` and `_toc.yml` (the Jupyter Book site build stays as it is). `exercises/`.
- Do not commit a PDF or EPUB file in this step. Step `56-build-books` does that.

## Done when

- The gate passes: the book document builds in the container and passes its checks, and the two documents that do not exist yet are reported as skipped.

## Record

Gate: `python3 book/test_build.py && python3 book/build.py --scratch`. Result on 2026-12-01: 30 unit tests passed. The scratch build made the book (16 sources) from fresh kernels and passed the five checks. It reported `study-guides` and `curriculum` as skipped. `python3 book/build.py --check --only book` also passed against a book PDF and EPUB that were built a moment before (and then removed; no book file is committed).

Notes for later steps:
- `docker/` did not change. The `book` target from step 02 has what the build needs.
- Two things in the notebooks are not repeatable, so `book/render.py` fixes them for the build only. A kernel startup file sets DuckDB to one thread (rows that tie in a sort come out in one order). A printed 14-digit time stamp (the `Foo_<stamp>` table name of chapter 11) becomes the fixed date of `book/metadata.yaml`. The repr of an object (`<... at 0x...>`) is not shown.
- `study-guides` is built when `study-guides/README.md` and every guide in its table exist. `--check` fails while one is missing.

## Resume notes

(none)
