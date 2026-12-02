# Print review of the PDF and EPUB files

- Date: 2026-12-02 (the review began 2026-12-01 and was finished the next day)
- Reviewer: an operator model (an AI agent that reads page images), not a person.
- Method: pages were rendered to images outside the repository and looked at one by one (sheets of six pages at 70 dpi); page text, fonts and word positions were also read with a PDF library to find wide tables, error lessons, headings at the foot of a page and text outside the margins. Each EPUB was opened as an archive.

## Page counts (after the repairs)

| File | Pages |
| --- | --- |
| `fuzzy-data-matching-with-sql.pdf` | 338 |
| `fuzzy-data-matching-with-sql-study-guides.pdf` | 97 |
| `curriculum.pdf` | 8 |

## Pages seen

Book (page numbers of the final build):
- Title page 1, table of contents 2 and 3, front page of the book 5.
- First page of each chapter: Preface 6, 01 27, 02 57, 03 91, 04 114, 05 132, 06 145, 07 153, 08 167, 09 187, 10 212, 11 249, 12 265, 13 298, 14 332. (The index page 5 and 15 notebooks are the 16 chapters; none is missing or doubled.)
- Wide result tables (14 and 15 columns): 14, 15, 16, 18, 23, 24, 239, 240, 242, 246, 259, 275, 281, 284, 285, 332, 333, 334, 335. Other tables: 17, 27, 45, 62, 160, 255, 336.
- Images: the sources of the book reference no image file and the PDF has no image on any page (checked by page, 0 images in 338 pages); the author photo and the screenshots in the repository root are not part of any notebook. The EPUB has no image either, as the archive lists none.
- Error lessons: 17, 45, 62, 66, 74, 78, 135, 136, 140, 180, 184, 190, 303 (all show "This query fails on purpose" and the real error text).
- Preface table with the caption "Our First Dataset": 17 (caption present).
- Bad Characters (invisible and unusual characters): 167, 168, 172, 175, 178; all glyphs show, no box or missing character.
- Others: 56, 90, 91, 120, 200, 212, 213, 230, 255, 285, 310, 336.

Study guides: title page 1, contents 2, index guide 7, first pages of guides 01, 02 and 05 (9, 15, 33), trace tables 10, 17, 29, plus 43, 63, 92.

Curriculum: all 8 pages.

EPUB: the nav of each file was read; the book lists the 16 chapters in order, the study guides list the 15 parts in order, the curriculum has its one chapter. The chapter "Email" (tables) and "Code Is Data, Too!" (tables, code) were opened as XHTML: tables are real `<table>` elements with head and body, code is in `<pre>`. No raw directive text (`:::`, `{note}`, `{ref}`, `{glossary}`, code fences, labels) in any EPUB.

## Defects found and repaired (all in `book/`)

1. Book p. 211 (before the repair; now 212 to 213): in chapter 10 the block "That's it. ... What Will We Want? ..." came out as one grey code block with raw Markdown (`**Last name**`, `## What Will We Want?`). Cause: the closing fence of the MyST `{glossary}` directive was read as the opening of a code block. Repaired in `book/render.py` (`split_fences` now keeps a directive fence together). Looked at again: pages 212 and 213 render as normal text.
2. Book p. 91 (chapter 03): an admonition ("Note") was split, with its title alone at the foot of the page and the body on the next. Repaired in `book/book.css` (admonitions do not break across pages, the title keeps with the body). Page 91 looked at again.
3. Book p. 90: a very long code line (the `soundex` macro, nested `regexp_replace(`) ran out of the code box into the page margin (to 577 pt of a 595 pt page). Repaired in `book/render.py` (`allow_code_breaks`, a zero width space after `(` and `,` in code blocks of the PDF only) and `book/book.css`. No word of any page is outside the text box now. Page 90 looked at again.

Two other attempts were dropped because they made it worse: a stricter word break for table headers (the 14 column table ran off the page) and `break-all` in code (it split words such as LIMIT).

## Defects not repaired

- Result tables with 14 or 15 columns (for example 14, 15, 23, 24, 332, 333): the table fits the page and is complete, the font is 7.5 pt (not scaled), above the 6 pt limit, but narrow columns split the column names (`i d`, `first _na me`, `phon e1`) and cell text in the middle of a word. Cause: a wide table in a portrait A4 page; no fix in `book/` found that keeps the table inside the page. Cosmetic, not a cut-off.

## For the owner / returned

- Notebooks (author text, not changed): book p. 74 and p. 180 show a yellow "TODO:" paragraph ("Any way to get this error message to wrap?", "Need to get the error above to wrap in production"). Decide whether to keep these in a printed book.
- The title pages show the date 2026-01-01. It comes from `book/metadata.yaml` so that a build is repeatable; set the real publication date there when you publish.
- Some short result tables show only a "Success" or "Count" header (for example book p. 178, 295): these are results of setup statements (DROP TABLE, INSERT). They are not an error, but a reader may wonder.
- Look at a wide table (p. 14 or 332) on paper once: the split column names are the thing to judge.
- There are no images in the book. If the author photo or the screenshots in the repository root are wanted, a notebook must reference them.
- Look at the page breaks of the long code cells (for example p. 275 to 276, p. 281) where a cell continues on the next page.

## Result

- `python3 book/build.py --check`: ok, 3 documents built and checked.
- No cut-off content, missing chapter, missing image (none is referenced) or raw markup remains.

approved-on: 2026-12-02
