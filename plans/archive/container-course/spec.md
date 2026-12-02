# Container, study guides and curriculum - specification and execution agreement

Status: approved (by the owner, 2026-12-01, by the request that started this plan)

Rules marked **documented** come from the owner's request or from a file in this repository. Rules marked **inferred** are the plan author's judgement. The owner can change them.

## Goal and exclusions

The book already runs from CSV files and DuckDB (plan `csv-duckdb`, in `plans/archive/`). This plan adds a container in which every example and exercise runs, a study guide for each chapter, a self-study curriculum, and PDF and EPUB editions of the three documents. It also does the fixes that the last plan left for the owner.

This plan does NOT: publish an image or a book; change what a lesson query teaches; add a database server; make a Windows container image; change the companion repository.

## Requirements

### R1. Every example and exercise runs in the container

- Basis: documented (owner request).
- The image builds from this repository with `docker build`. A reader needs only Docker and this repository.
- The image has two build targets. `exercises` runs the terminal path, the notebooks and the course labs. `book` adds the tools that build the PDF and EPUB files.
- The DuckDB versions are pinned. The container is the reference environment: an expected result in a case file is the result in the container.
- The exercises run with no network in the container and as a user that is not root.
- The reader works in a writable copy. The checkout on the host does not change. One command restores the copy.
- The native path (a virtual environment on the host) stays documented and stays in the gate. The container does not replace it.
- Example: `python3 exercises/container.py exec -- python3 exercises/run.py 03` passes. The same command with a broken case fails with the exit code of the inner command.
- Acceptance check: `python3 exercises/test_container.py` and `python3 exercises/container.py exec -- python3 exercises/run.py --all`.

### R2. Sample data is in the container, and error lessons fail as the book shows

- Basis: documented (owner request).
- An example must not depend on the host: no absolute host path, no home directory of a real person, no current date or time zone of the host, no locale of the host, no network, no file outside the repository.
- If an example needs a file that does not exist, a sample file is added under `data/samples/NN/` with a `README.md` beside it. Sample data is synthetic. No real personal data.
- A lesson that demonstrates an error has a case that expects the error. The error text that the notebook shows the reader is the text that the pinned DuckDB prints in the container.
- Example: the SQL Server form `SELECT TOP 10` in the preface fails in the container with a parser error, and the case expects that error.
- Acceptance check: `python3 exercises/container.py exec -- python3 exercises/run.py NN` for each chapter, and the container record `exercises/cases/NN/container.md`.

### R3. Keep the book, and make the added text sound like it

- Basis: documented (plan `csv-duckdb` R1; owner's "Left for you" list, voice).
- The baseline of the author's text is commit `6a497f1`. Each original paragraph stays verbatim, unless `exercises/original-text/NN.tsv` records the change with its reason.
- The text that plan `csv-duckdb` added (prompts, DuckDB notes, transitions) gets a voice pass that follows `plans/container-course/voice.md`. The lesson SQL, the case IDs and the expected results do not change in a voice pass.
- Chapter order, titles, credits, the author photograph and the illustrations stay.
- Acceptance check: `python3 exercises/check_voice.py NN` for each chapter, and the operator record `records/voice-review.md`.

### R4. A study guide for each chapter

- Basis: documented (owner request; the model is the study guides of `learn-programming-the-weird-way`).
- Chapters 01 to 14 each have one guide in `study-guides/`. Each guide has the sections of `plans/container-course/guide-template.md`, in that order.
- A guide does not repeat the chapter. It makes the reader identify the matching rule, trace one pair of records by hand, predict before a run, and prove a claim with a query.
- Each trace and each guide exercise has a case in `study-guides/cases/NN/` that passes in the container. A statement about a result is true in the container.
- Each guide has answers in `study-guides/answers/NN.md`. The guide does not show the answers.
- Acceptance check: `python3 study-guides/check_guides.py NN` and `python3 exercises/container.py exec -- python3 exercises/run.py --guide NN`.

### R5. A curriculum for self-study, with a capstone

- Basis: documented (owner request).
- `docs/curriculum.md` gives a course of 14 weeks plus a setup week. It follows the reading order of `_toc.yml` (Dates before Email). The required parts are in `plans/container-course/curriculum-outline.md`.
- Each week names a question, the chapter, the guide, the course lab or the exercises, and the time for the required work.
- The last week is a capstone lab: a new dirty list in `data/capstone/` to match against the customers, with a truth file and a checked reference solution. The student files do not contain the answers.
- Acceptance check: `python3 study-guides/check_guides.py --curriculum` and `python3 exercises/container.py exec -- python3 exercises/run.py --course capstone`.

### R6. PDF and EPUB editions of the three documents

- Basis: documented (owner request; the model is `learn-programming-the-weird-way`).
- `python3 book/build.py` builds six files in the repository root: `fuzzy-data-matching-with-sql.pdf` and `.epub`, `fuzzy-data-matching-with-sql-study-guides.pdf` and `.epub`, `curriculum.pdf` and `.epub`.
- The build runs in the `book` target of the container, from fresh notebook runs. Saved outputs do not count.
- The build is inferred to use pandoc with WeasyPrint for PDF and pandoc for EPUB, so that one tool chain builds all three documents. Another tool chain is permitted if it meets the same checks.
- The printed book shows each query and its result. An expected error shows as the lesson shows it. An unexpected error fails the build.
- `python3 book/build.py --check` compares the committed files with a fresh build by text and structure.
- Acceptance check: `python3 book/build.py --check`, and the operator record `records/print-review.md`.

### R7. Carry-over fixes from the last plan

- Basis: documented (owner's "Left for you" list after plan `csv-duckdb`).
- R7a. The preface gets its sentence back: "There is also a caption on the results table, 'Our First Dataset.'" The result table that the sentence describes shows that caption.
- R7b. Chapter 09 shows no path with the name of a real person. The example paths are paths that exist in the container.
- R7c. The files `.vs/`, `Course/.vs/` and the two `.ipynb_checkpoints` folders are not tracked, and `.gitignore` keeps them out.
- R7d. `Course/Lab-Files-For-Students.zip` is self-contained: a student with only the zip (and DuckDB) can run the labs. It still has no solution file and no truth file.
- R7e. Windows, macOS and Linux each run the load test and the lesson cases in CI. `exercises/verification.md` names the result for each system, or names it "unverified".
- R7f. `docs/changes-to-original-text.md` lists each change to the author's original text across both plans, with the reason, so that the author can review them in one place.
- Acceptance check: the gates of steps `01-hygiene`, `10-chapter-00`, `19-chapter-09`, `51-course-bundle`, `53-ci`, `60-verify`.

## Constraints and assumptions

- The repository checks of plan `csv-duckdb` stay green: `check_inventory.py`, `test_data.py`, `test_load.py`, `test_runner.py`, `run.py --all`, `check_book.py`, `scripts/check_context.py`.
- Docker is available on the machine that runs the loop. The image build needs a network. A container run for an exercise does not.
- `test_data.py` and `check_inventory.py` read the baseline commit with Git, so they run on the host, not in the container (the image has no Git history). Inferred; this is acceptable because they check the source data, not a reader example.
- The owner decides the license and the publication of the six book files. This plan only builds them.

## Domain challenge

- *A pinned DuckDB differs from the one on the host.* Then a case can pass in one place and fail in the other. Rule: the container result is the reference. Step `02-container` pins the versions that `exercises/verification.md` records as verified, so that both places agree at the start.
- *An error text changes with a DuckDB version.* Cases match the stable part of the message, and the pin holds the rest.
- *A voice pass changes a fact.* The gate runs every case of the chapter again, and `check_voice.py` proves that the SQL and the case IDs are the same.
- *A guide teaches a result that is an accident of the data.* The guide template makes the author label each claim as a rule of SQL, a rule of DuckDB, or a property of this data, with a query as evidence.
- *Two steps run at the same time and build the image.* The image tag comes from the content of the build inputs, so two builds of the same inputs give the same image.

## Delegated authority

- The executor MAY: add files under the paths in `touches`; add sample data; reword text that plan `csv-duckdb` added; record a change to original text when a requirement needs it (R7a, R7b, or a reproduced defect); install nothing on the host.
- The executor MUST NOT: weaken, skip or delete a gate or an existing check; change what a lesson query teaches; change a file outside `touches`; push, publish or change a remote; write a secret or a personal path.

## Acceptance and evidence

- Protected checks: all checks named in "Constraints and assumptions", and the new checks `test_container.py`, `check_voice.py`, `check_guides.py`, `build.py --check`, after the step that creates each one has merged.
- Combined validation after parallel steps merge: the gate of step `60-verify`.
- Evidence goes in the step record and, for the whole plan, in `exercises/verification.md`.

## Escalate when

A requirement contradicts another; a lesson can not run in the container without a change to what it teaches; a protected check can not pass as written; a tool that a step needs is refused. Name the decision that is necessary. A failed test inside the scope is normal work: diagnose, repair, continue.

## Exceptions and retirements

None at the start. Record each one here with its kind (incorrect test, outdated documentation, withdrawn requirement, tolerated violation), the reason and who decided.
