---
id: f01-declare
status: done
depends_on: []
touches:
  - test-levels.toml
  - tests/test_levels_parity.py
  - plans/test-levels/records/declare.md
  - plans/AGENTS.md
  - plans/test-levels/steps/f01-declare.md
lane: none
requirements: [R1]
gate: test -s test-levels.toml && python3 tests/test_levels_parity.py && ! grep -q 'levels.regression' test-levels.toml && grep -q '^validator: ok$' plans/test-levels/records/declare.md && grep -q '^full-level: passed$' plans/test-levels/records/declare.md && grep -q '^verdict: fresh$' plans/test-levels/records/declare.md && grep -Eq '^base-commit: [0-9a-f]{40}$' plans/test-levels/records/declare.md && grep -Eq '^runner-commit: [0-9a-f]{40}$' plans/test-levels/records/declare.md && (test ! -f scripts/build_indexes.py || python3 scripts/build_indexes.py --check) && python3 scripts/plan_preflight.py plans/test-levels && (test ! -f scripts/check_context.py || python3 scripts/check_context.py) && git diff --check
claimed_by: ""
claimed_at: ""
evidence: "2026-12-15: gate parts passed on 31ba3518cbb1 (parity test ok; levels validate ok; full check CHECK PASSED in 63.6 s; verdict fresh; build_indexes --check, plan_preflight, check_context, git diff --check clean). See plans/test-levels/records/declare.md."
---

# Declare the full level from the release checks

## Change

- This repository may lack `scripts/build_indexes.py`, `scripts/check_context.py` or `plans/AGENTS.md`. Run a script only if it exists; the gate does the same. Create no `plans/AGENTS.md`. A `python3 -I` call with a literal path outside this worktree is allowed. To list or read files there, use the Glob and Read tools, not `ls` or `cat`.
- If `scripts/build_indexes.py` exists, run it first. Commit.
- Find the runner (see `plan.md`).
- Find the release checks of this repository: the commands of its workflow, its scripts and the section of `AGENTS.md` about local checks.
- `test-levels.toml` (new, at the root): `schema_version = 1` and `[levels.full]` with those commands. `timeout_minutes`: three times the longest run, at least 10. `ci_workflow` names the workflow file, if there is one. Put each command that runs only in hosted CI in `ci_only`. No `ids`. No other level.
- `tests/test_levels_parity.py` (new). Standard library only. Do not import runner code. It checks the keys that it uses. If `ci_workflow` is set, it compares the workflow commands with the full level after the known differences (name each one). A changed copy in memory must be found.
- Write `plans/test-levels/records/declare.md` with a `gist` key in the front matter, then these lines. Write a line only after you proved it.
  - `base-commit: <40-character commit before your change>`
  - `runner-commit: <40-character commit of the runner>`
  - `validator: ok` after `python3 -I <runner>/lib/levels.py validate test-levels.toml` prints `levels: ok`.
  - `full-level: passed` after `python3 -I <runner>/lib/checkpoint.py check . test-levels <scratch>/rt/test-levels <head> --level full` ends with `CHECK PASSED`. Commit first.
  - `verdict: fresh` after `python3 -I <runner>/lib/evidence.py status . test-levels <scratch>/rt/test-levels` prints `verdict fresh`.
- List each command with its source and time. Name each skipped check with its reason and next check.

## Do not change

- `.github/workflows/`, `controls.toml`, the pin, the gate and any existing plan. Any file outside `touches`.

## Done when

- The gate passes. Record the revision, the commands, the results and each skipped check in "Resume notes".

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If you cannot finish, write "Resume notes" below. Keep the status `in_progress`.

## Resume notes

Worker, 2026-12-15: work is committed. The index rebuild (`plans: rebuild agent indexes`) and the declaration commit (`test-levels: declare the full level and add a parity test`) are in the branch. The checks ran on `31ba3518cbb1`: `levels.py validate` printed `levels: ok`; `checkpoint.py check ... --level full` ended with `CHECK PASSED` (63.6 s); `evidence.py status` printed `verdict fresh`; `python3 tests/test_levels_parity.py` printed `ok`. Details are in `plans/test-levels/records/declare.md`. Skipped: macOS and Windows native jobs (hosted only). Next verification: the gate.

## Orchestrator note

Orchestrator, 2026-12-15: the first attempt found that the host `python3` has no `duckdb` and no `nbformat`, and `pip install` is refused. Do not install packages. Run the exercise checks in the course container, which carries the pinned packages: `python3 exercises/container.py exec -- python3 exercises/test_load.py`, `python3 exercises/container.py exec -- python3 exercises/test_runner.py`, `python3 exercises/container.py exec -- python3 exercises/run.py --all`, and on the host `python3 exercises/test_container.py` and `python3 scripts/plan_preflight.py --all`. The orchestrator ran these on the base commit: all pass (1 s, 19 s, 30 s, 13 s; the image was already built). Set `exclusive = true` on the full level, because it uses Docker. The parity test names the host-to-container change as a known difference from the workflow commands. The commit `5557749` of the first attempt (index rebuild) is not on the plan branch; run `python3 scripts/build_indexes.py` again.
