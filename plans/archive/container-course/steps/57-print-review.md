---
id: 57-print-review
status: done
depends_on: [56-build-books]
touches:
  - plans/container-course/records/print-review.md
lane: none
gate: test -s plans/container-course/records/print-review.md && grep -q "^approved-on: " plans/container-course/records/print-review.md
agent: operator
requirements: [R6]
claimed_by: operator
claimed_at: "2026-12-02T13:23:11Z"
evidence: gate passed 2026-12-02 (operator step, driver-verified)
---
# Operator: look at the pages of the three PDF files and the EPUB files

A check of text can not see a bad page. This step needs a reader that can look at page images. The driver starts no agent.

## Action

- Render pages of each PDF to images and look at them: the title page, the table of contents, the first page of each chapter or guide, each page with a wide result table, each page with an image, each page with an error lesson, and ten more pages at random in the book.
- Look for: a table or code line that is cut or runs off the page, a heading alone at the foot of a page, an image that is missing or too large, an error lesson that looks like a broken build, a caption that is missing (the preface table must show "Our First Dataset"), a font that falls back.
- Open each EPUB (unzip it, or use a reader program) and check the table of contents, one chapter with tables and one with images.
- Repair what fails in `book/` on the plan branch and build again (`python3 book/build.py`, then `python3 book/build.py --check`), or return the defect to its step.
- Write `plans/container-course/records/print-review.md`: the date, the pages seen, the defects found and repaired, what the owner should look at, and a line `approved-on: <date>`.

## Done when

- The gate passes: the record exists and has the `approved-on:` line.

## Record

Write the gate command, the result and the date here when the gate passes. If you cannot finish, write what remains under "Resume notes".

## Resume notes

(none)
