# Goal: the book in a container, with study guides and a self-study course

## Ralph loop prompt

Use this prompt for each loop iteration. It has no chat history, so keep it complete.

> You work on plan `container-course` in this repository. Read `AGENTS.md`, then `plans/container-course/goal.md` and the adjacent `plan.md` and `spec.md`.
> Open the step file you were given. Read its "Resume notes" and the worktree history. Work only in the worktree you were given, on its branch.
> Do only that step. Change only the files in `touches`.
> The tools of this plan are Python scripts in the repository, for example `python3 exercises/container.py` and `python3 book/build.py`. Use them as `plan.md` says.
> Run the `gate` command from the repository root. If it fails, find the cause and fix it. Do not weaken or delete the gate.
> When the gate passes, write the command, the result and the date in the step record, and commit.
> If you cannot finish, write what remains under "Resume notes" in the step file, and commit.
> If you are blocked, or a tool that the step needs is refused, write the failed check and the necessary decision under "Resume notes". Do not guess.
> Never write secrets, personal data or personal paths in any file. Write new plan and tool text in Simplified Technical English. Write reader text as `voice.md` says.
> Leave pushing and publication to the owner.

## Goal

A reader starts one container and runs every example and exercise of *Fuzzy Data Matching with SQL* in it. The examples that show an error fail in the container with the error that the book shows. A study guide for each chapter and a self-study curriculum go with the book. The book, the study guides and the curriculum each build to a PDF and an EPUB.

## Done when

- `python3 exercises/container.py exec -- python3 exercises/run.py --all` passes with no network in the container.
- Each chapter from 01 to 14 has a study guide, and each guide exercise has a case that passes in the container.
- `docs/curriculum.md` gives a week-by-week course that ends in a capstone lab with checked answers.
- `python3 book/build.py --check` passes: the six committed files (PDF and EPUB of the book, the study guides and the curriculum) agree with a fresh build.
- The carried-over fixes of `spec.md` R7 are done.
- `exercises/verification.md` records the final replay, and the operator records in `records/` are approved.

## Out of scope

- Publication of an image to a registry, and publication of the books.
- A change to what a lesson query teaches.
- A return to SQL Server, or a Windows container image.
- The companion `fuzzy-examples` repository.
