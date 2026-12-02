---
id: 23-book
status: done
depends_on: [05-chapter-00, 06-chapter-01, 07-chapter-02, 08-chapter-03, 09-chapter-04, 10-chapter-07, 11-chapter-05, 12-chapter-06, 13-chapter-08, 14-chapter-09, 15-chapter-10, 16-chapter-11, 17-chapter-12, 18-chapter-13, 19-chapter-14, 20-course-review, 21-course-matching, 22-course-generated]
touches:
  - README.md
  - index.md
  - _config.yml
  - _toc.yml
  - Course/Lab-Files-For-Students.zip
  - Course/README.md
  - Setup/README.md
  - exercises/check_book.py
  - exercises/README.md
lane: none
gate: python3 exercises/check_book.py
requirements: [R1, R2, R3, R4]
claimed_by: claude sonnet
claimed_at: "2026-12-01T22:32:36Z"
evidence: gate passed 2026-12-01 (driver-verified)
---

# Build the book with fresh kernels and publish the reader path

Connect README, index and course instructions to the CSV/DuckDB quick start. Preserve the existing _toc.yml reading order, including Dates before Email. Audit each old setup or download link. Label obsolete server setup as archival and regenerate the student archive from the verified DuckDB lab sources. Keep the reader path self-contained in this repository.

Set the book build to fail on unexpected errors. Render the TOC in a clean temporary tree with saved outputs and caches cleared. Run all 15 notebooks, check chapter titles, required exercise anchors, local data/SQL links and paired lab downloads. Ensure bundled exercises can resolve their prerequisites using the documented instructions. Compare archive membership and content with source. Avoid committing generated HTML, database files or host-specific output.

## Resume notes

2026-12-01: `python3 exercises/check_book.py` passes all 8 checks (TOC order, config, titles, links, labs and
archive, prerequisites, 15 fresh-kernel notebooks, clean-tree build). Zip regenerated from
`Course/Lab-Files-For-Students/`. Handoff: `00-Preface.ipynb` has a docutils markup ERROR (adjacent
transitions, `---` twice); the check reports it as a note. Notebooks are outside this step's `touches`.
