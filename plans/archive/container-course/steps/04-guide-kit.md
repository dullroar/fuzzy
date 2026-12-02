---
id: 04-guide-kit
status: done
depends_on: [03-runner]
touches:
  - study-guides/README.md
  - study-guides/check_guides.py
  - study-guides/test_check_guides.py
  - study-guides/fixtures/*
lane: none
gate: python3 study-guides/test_check_guides.py
requirements: [R4, R5]
claimed_by: claude sonnet
claimed_at: "2026-12-02T00:51:37Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Make the study guide index and the guide checker

Read `plans/container-course/guide-template.md` and `plans/container-course/curriculum-outline.md`. They are the rules. This step turns them into a check.

## Change

- `study-guides/README.md`: the front page of the guides. Say what a guide is for and how every guide works (the eleven sections, in the words of a reader, not of the template). Add a table of the 14 guides with the columns Guide, Chapter and Core question. Use these file names and questions (the guide steps make the files):
  - `study-guides/01-select-review.md`, chapter 01 (A SELECT Review): What does a query promise about rows and their order, and what does it leave to chance?
  - `study-guides/02-functions.md`, chapter 02 (Function Junction): Which function changes a value, which changes only its shape, and what does NULL do to each?
  - `study-guides/03-names.md`, chapter 03 (Names, Names, Names): When are two names the same person?
  - `study-guides/04-locations.md`, chapter 04 (Location, Location, Location): Which part of an address names a place, and which part is only spelling?
  - `study-guides/05-email.md`, chapter 05 (Email): Which parts of an email address matter for a match?
  - `study-guides/06-phone-numbers.md`, chapter 06 (Phone Numbers): What is left of a phone number when you keep only the digits?
  - `study-guides/07-dates.md`, chapter 07 (Dates, Dates, Dates): Which date did the text mean?
  - `study-guides/08-bad-characters.md`, chapter 08 (Bad Characters): Which characters are in the field that you can not see?
  - `study-guides/09-orthogonal-data.md`, chapter 09 (Orthogonal Data): Which independent fields can confirm a match, and which can reject one?
  - `study-guides/10-scoring.md`, chapter 10 (The Big Score): How do weights turn weak signals into a decision, and where is the threshold?
  - `study-guides/11-data-quality.md`, chapter 11 (Data Quality, or GIGO): How do you measure the dirt before you match?
  - `study-guides/12-pipeline.md`, chapter 12 (Tying It All Together): Does the whole pipeline find the right pairs, and can you explain each one?
  - `study-guides/13-code-is-data.md`, chapter 13 (Code Is Data Too): When is a query result the next query?
  - `study-guides/14-data-model.md`, chapter 14 (Data Model): What in the model makes matching possible, and what makes it hard?
  Say that chapter 00 has no guide: the container page `docker/README.md` is the start. Write as `voice.md` says for guides.
- `study-guides/check_guides.py`, standard library only, with a `Run me when:` line:
  - `check_guides.py NN`: the guide for chapter `NN` exists with the name above; it has the title line, the core question line and the chapter and answers links; it has the eleven `##` headings of the template in order; it has 1200 to 2200 words; each relative link resolves; each case ID that the guide names (`SG<NN>-...`) is in `study-guides/cases/NN/cases.json` and each case in that file is named in the guide or in the answer file; `study-guides/answers/NN.md` exists and has one heading for each exercise and each self-check question; the guide has at least three exercises and four self-check questions; no personal path.
  - `check_guides.py --all`: all 14 guides, and the README table links each guide.
  - `check_guides.py --curriculum`: `docs/curriculum.md` has the required sections of the outline in order, a week table with weeks 0 to 14, a link to each chapter notebook, to each guide and to each file in `Course/Lab-Files-For-Students/`, and each relative link resolves.
- `study-guides/test_check_guides.py`: the gate. With fixtures in `study-guides/fixtures/` (one small good guide and its case and answer files), prove that the good guide passes and that each rule above fails when it is broken (make the broken copies in a temporary folder). `--all` and `--curriculum` are tested on fixtures in the same way, because the real files do not exist yet.

## Do not change

- `exercises/`. The template and the outline.

## Done when

- The gate passes.

## Record

Write the gate command, the result and the date here when the gate passes. If you cannot finish, write what remains under "Resume notes".

## Resume notes

(none)
