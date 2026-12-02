---
id: 03-runner
status: done
depends_on: []
touches:
  - exercises/run.py
  - exercises/notebook.py
  - exercises/test_runner.py
  - exercises/check_voice.py
  - exercises/test_check_voice.py
  - exercises/original-text/*
  - exercises/test_data.py
lane: none
gate: python3 exercises/test_runner.py && python3 exercises/test_check_voice.py && python3 exercises/check_voice.py --all && python3 exercises/test_data.py && python3 exercises/run.py --all
requirements: [R2, R3, R4, R5]
claimed_by: claude sonnet
claimed_at: "2026-12-02T00:42:11Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Give the runner the features that the later steps need

Later steps can not change the shared runner. Give them what they need now.

## Change

- `exercises/notebook.py`: `case(case_id, caption=None)`. With a caption, the result table shows it as a table caption in the notebook. Add a test.
- `exercises/run.py`:
  - `--guide NN` runs the cases in `study-guides/cases/NN/cases.json` (SQL only, same case format, a fresh in-memory database for each case). `--guide all` runs each guide folder that exists. A guide folder with no case fails.
  - `--course SECTION` works for any folder under `exercises/course/` that has a `cases.json`, so that a new section `capstone` needs no change to the runner.
  - `--all` runs chapters 00 to 14, each course section that exists and each guide folder that exists. It prints one result line for each unit.
  - A case can expect an error. Make sure the case format can also state a part of the error text that must be in the message (`"error": "text"` matches as a substring, ignoring case). If the format has this already, add only the missing test.
  - A case can read a sample file. Paths in SQL are relative to the repository root. Document it in the help text.
- `exercises/test_runner.py`: tests for each feature above, with small fixtures in a temporary folder. A missing guide folder, an empty case file, a wrong error text and a wrong caption must each fail.
- `exercises/original-text/NN.tsv` for `NN` from 00 to 14: the record of each paragraph of the baseline (`6a497f1`) that is not verbatim in the notebook now. Columns: `paragraph` (the first 12 words of the baseline paragraph), `sha` (the first 12 characters of the SHA-256 of the baseline paragraph), `class` (`dialect`, `defect`, `setup`, `screenshot`, or `removed`), `reason` (one line, with the defect or inventory ID if there is one). Make these files from the real difference. The reasons are in `exercises/verification.md` and the `defects.md` files. A chapter with no change gets a file with only the header line.
- `exercises/check_voice.py NN` (and `--all`), with a `Run me when:` line. A paragraph is a block of a Markdown cell between blank lines. The check fails when:
  1. A baseline paragraph of notebook `NN` is not verbatim in the notebook and has no row in `exercises/original-text/NN.tsv`, or a row has no matching baseline paragraph.
  2. The code cells of the notebook differ from the code cells at the commit where this plan started. Read that commit from `git merge-base HEAD main`. If the two are the same commit (on `main` after the merge), skip this part and print that it was skipped. A code cell can change only if `exercises/cases/NN/container.md` names its case ID.
  3. An added paragraph breaks a mechanical rule of `plans/container-course/voice.md`: it holds "the original book chose" or "for the author"; or it is made only of bold labels and code spans with fewer than 8 other words.
  The check prints the count of original paragraphs, changed paragraphs and added paragraphs.
- `exercises/test_check_voice.py`: prove that each of the three failures is found, on a copy of one notebook in a temporary Git repository or with small fixtures.
- `exercises/test_data.py`: it must accept the new folders `data/samples/` and `data/capstone/` (they are not part of the legacy comparison), and still fail if one of the six canonical CSV files changes.

## Do not change

- The notebooks, the case files, `data/`. The meaning of an existing option of `run.py`.

## Done when

- The gate passes. `python3 exercises/check_voice.py --all` passes on the notebooks as they are now.

## Record

Gate: `python3 exercises/test_runner.py && python3 exercises/test_check_voice.py && python3 exercises/check_voice.py --all && python3 exercises/test_data.py && python3 exercises/run.py --all`. Result: passed, 2026-12-01 (`run.py --all`: all 18 units).

Decisions for later steps:

- A new course section that is not in `exercises/inventory.tsv` (for example `capstone`) sets `"inventoried": false` at the top of its `cases.json`. Guide cases skip the inventory check.
- `check_voice.py` runs the label-only rule (rule 3) only on paragraphs that are not in the notebook at the start commit. Chapters 01, 02, 03, 08, 09 and 10 hold older label-only paragraphs that the gate would reject. The chapter steps repair them. The banned phrases are checked in every added paragraph. The code check and the label rule are skipped when HEAD is the merge base.
- `case(case_id, caption=None, show_sql=True)`: `show_sql` is now the third argument.
- The original-text records hold 20 rows: 11 in chapter 00, 5 in chapter 02, 4 in chapter 08. Other chapters hold only the header.

## Resume notes

(none)
