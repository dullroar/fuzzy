---
gist: "Read me when: you need the proof that the full level of test-levels.toml was declared, with its commands, sources and times."
---

# Record: declare the full level

base-commit: 3fdfebeefdb5ef19824db474962ffaaad93b6f6c
runner-commit: a47f0d493f0858d3a567b382e79c1f28efc0c84a
validator: ok
full-level: passed
verdict: fresh

Checked revision: `31ba3518cbb1` (tree `d1e0ce778eb4`). Runner: `<runner>`. Scratch: `<scratch>`.

## Commands of the full level

| # | Command | Source | Time |
| --- | --- | --- | --- |
| 1 | `python3 exercises/container.py exec -- python3 exercises/test_load.py` | workflow job `native`, run in the container | 1.0 s |
| 2 | `python3 exercises/container.py exec -- python3 exercises/test_runner.py` | workflow job `native`, run in the container | 20.9 s |
| 3 | `python3 exercises/container.py exec -- python3 exercises/run.py --all` | workflow job `container`; `memory/test-ci-coverage.md` | 29.0 s |
| 4 | `python3 exercises/test_container.py` | workflow job `container`; `memory/test-ci-coverage.md` | 12.7 s |
| 5 | `python3 scripts/plan_preflight.py --all` | workflow job `preflight`; `memory/test-ci-coverage.md` | 0.0 s |

Total 63.6 s. `timeout_minutes = 10` (three times the longest run, at least 10). `exclusive = true`, because the level uses Docker.

## Known differences from the workflow

- The workflow `native` job runs commands 1 and 2 on the host. The host python has no `duckdb` and no `nbformat`, so the full level runs them in the course container.
- The `pip install` steps of the workflow set up a hosted runner. The full level has no setup.
- The workflow runs `run.py --all` in three jobs. The full level runs it once, in the container.
- `tests/test_levels_parity.py` names each difference and fails if a command differs.

## Skipped checks

- The `native` job on `macos-latest` and `windows-latest`. Reason: they need hosted runners. Remaining risk: a platform fault. Next check: the hosted `exercises` workflow on the pull request.
- The native run of `run.py --all` on the host. Reason: missing packages, and installs are refused. Next check: hosted `native (ubuntu-latest)`.
- `ci_only` is empty: each workflow command has a local form.
