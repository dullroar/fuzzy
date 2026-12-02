---
gist: "Read me when: working on the container for the exercises, the study guides, the curriculum, or the PDF and EPUB builds of the Fuzzy book."
---

# Plan: the book in a container, with study guides and a self-study course

This file is the high-level plan. The detail is in `steps/`. The requirements and the acceptance checks are in [spec.md](./spec.md). The [goal](./goal.md) has the loop prompt.

Three more files in this folder are rules for the steps: [voice.md](./voice.md) (how reader text must sound), [guide-template.md](./guide-template.md) (the sections of a study guide) and [curriculum-outline.md](./curriculum-outline.md) (the sections and weeks of the curriculum).

## Approach

Plan `csv-duckdb` (in `plans/archive/`) made the book run from CSV files and DuckDB. This plan builds on it in four layers.

1. **Foundation.** One Dockerfile with two targets, and one command, `python3 exercises/container.py`, that runs anything in the container against the files of the current worktree. The shared runner gets the features that later steps need, so that later steps do not have to change shared files.
2. **Chapters.** One step for each chapter. It makes the chapter independent of the host, adds sample data where an example needs it, makes each error lesson fail as the book shows, and gives the text that the last plan added the author's voice.
3. **Guides and course.** One step for each study guide, a capstone lab, a student zip that runs on its own, and the curriculum.
4. **Books and proof.** One build tool makes the PDF and the EPUB of the book, the guides and the curriculum in the container. Operator steps cover what a loop agent can not judge or do: voice, printed pages, CI on three systems, and the reader path from a clean clone.

The container is the reference environment: an expected result is the result in the container. The native path stays supported and stays in the gates.

## Steps

| Step | Goal | Depends on |
| --- | --- | --- |
| 01-hygiene | Stop tracking editor and checkpoint files | none |
| 02-container | Build the container and the command that runs things in it | none |
| 03-runner | Give the runner guide cases, captions, error text and the voice check | none |
| 04-guide-kit | Make the study guide index and the guide checker | 03-runner |
| 05-book-kit | Make the tool that builds the PDF and EPUB files | 02-container |
| 10-chapter-00 to 24-chapter-14 | One chapter each: container check, sample data, voice pass | 02-container, 03-runner |
| 31-guide-01 to 44-guide-14 | One study guide each, with checked cases and answers | 04-guide-kit, the chapter step of the same chapter |
| 50-capstone | The capstone lab: a new dirty list, a truth file, a checked solution | 02-container, 03-runner |
| 51-course-bundle | Make the student zip run on its own | all chapter steps, 50-capstone |
| 52-curriculum | Write the curriculum | all guide steps, 50-capstone |
| 53-ci | Run the exercises in CI on Linux, macOS and Windows | 02-container |
| 54-reader-docs | Connect the reader documents to the container, the guides and the curriculum | 05-book-kit, 51-course-bundle, 52-curriculum |
| 55-voice-review | Operator: read the added text for voice | all chapter and guide steps, 52-curriculum |
| 56-build-books | Build and commit the six book files | 54-reader-docs, 55-voice-review |
| 57-print-review | Operator: look at the pages | 56-build-books |
| 59-ci-evidence | Operator: push, read the CI result, record it | 53-ci, 56-build-books |
| 60-verify | Run everything together and write the verification record | 51-course-bundle, 57-print-review, 59-ci-evidence |
| 61-audit | Operator: reader path from a clean clone, and the final audit | 60-verify |

## Parallelism

- `01-hygiene`, `02-container` and `03-runner` have no dependency and touch different files. They can run together.
- After `02-container` and `03-runner`: the 15 chapter steps, `04-guide-kit`, `05-book-kit`, `50-capstone` and `53-ci` can run together. Each chapter step owns its notebook, its case folder, its sample folder and its original-text record.
- A guide step starts when its chapter step and `04-guide-kit` are done. The 14 guide steps own separate files.
- The steps from `51` on are mostly serial. They join the work.
- Three or four jobs are a good number. A container gate uses one container for each job.

## Loop environment

These facts are true for the machine that runs the loop. They are not reader requirements.

- `python3` on `PATH` is a virtual environment with `duckdb`, `jupyter-book` 1.x, `nbclient`, `nbformat`, `ipykernel` and `pandas`. The `duckdb` command line program and Docker are installed. pandoc and WeasyPrint for the books are only in the `book` target of the container.
- The tools of this plan are repository scripts that you run with `python3`: `exercises/container.py` (build an image, run a command in a container), `book/build.py` (build the books in the container), and the checks. Step `02-container` makes the first one. A step that comes later uses it and does not change it.
- You cannot install packages on the host. If a host tool is missing, or a tool that the step needs is refused, write its name under "Resume notes" and stop as blocked. The operator then runs that step.
- An image build needs a network and can take some minutes the first time. A run in the container has no network.
- `zip` and `unzip` are not installed on the host. Use the Python `zipfile` module.
- If a shared file outside your `touches` has a defect that stops your gate, do not change it. Write the file, the failing input and the necessary change under "Resume notes", commit, and stop as blocked. The operator repairs shared files.
- Record each reproduced defect in the `defects.md` of your case folder, one table row for each defect: inventory or case ID, original location, failing input, expected behavior, passing case.
- Commit only source files and, in step `56-build-books`, the six book files. Do not commit `_build`, database files, executed notebook copies, images of pages or logs.
- Operator steps (`55`, `57`, `59`, `61`) start no agent. The driver stops with "waiting for operator" when only they can run. The operator does the action, writes the record and starts the driver again.

## Risks

- **A pinned DuckDB gives another result than the host.** `02-container` pins the versions that are verified now. From then on the container result is the reference, and CI pins the same version.
- **A voice pass changes a fact or the author's text.** `check_voice.py` proves that original paragraphs and code cells are the same, the chapter gate runs each case again, and `55-voice-review` reads the result.
- **A guide states a result that is not true.** Each stated result has a case that runs in the container. The final audit does three guides by hand.
- **A PDF has bad pages that a text check can not see.** `57-print-review` looks at page images.
- **A check that reads the plan folder breaks when the plan moves to the archive.** No check of this plan reads `plans/container-course/`. Run the gate of `60-verify` again after the archive move and before the pull request.
- **A loop agent can not use a tool.** The step stops as blocked with the name of the tool, and the operator runs it with an agent that has full tools.
