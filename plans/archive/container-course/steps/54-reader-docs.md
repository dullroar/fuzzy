---
id: 54-reader-docs
status: done
depends_on: [05-book-kit, 51-course-bundle, 52-curriculum]
touches:
  - README.md
  - index.md
  - exercises/README.md
lane: none
gate: python3 exercises/check_book.py --static && python3 study-guides/check_guides.py --all && python3 scripts/check_context.py
requirements: [R1, R4, R5]
claimed_by: claude sonnet
claimed_at: "2026-12-02T01:45:33Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Connect the reader documents to the container, the guides and the curriculum

## Change

- `README.md`: a "Start here" part near the top with two paths: the container (link `docker/README.md`) and the native setup (link `exercises/README.md`). Then links to the study guides (`study-guides/README.md`), the curriculum (`docs/curriculum.md`), the course labs (`Course/README.md`) and the names of the six book files that step `56-build-books` writes to the repository root. Keep what the README says about the book.
- `exercises/README.md`: one short section that points to the container as the reference environment, and says that a result in a case file is the result in the container. Keep the native instructions.
- `index.md` is the front page of the book and is the author's text. Add only one short paragraph at the end that points to the container, the study guides and the curriculum. Do not change the text that is there.
- Run each command that you write in a fenced block, one time, and make sure it works as printed.

## Do not change

- `docker/README.md`, `Course/README.md`, the notebooks, the guides, the curriculum.

## Done when

- The gate passes.

## Record

Gate: `python3 exercises/check_book.py --static && python3 study-guides/check_guides.py --all && python3 scripts/check_context.py`. Result: pass (6 static checks, guides ok, context ok). Date: 2026-12-01.

## Resume notes

(none)
