---
gist: "Read me when: you need to shorten the fuzzy test gate and preserve coverage."
---

# DuckDB exercises and notebook/container checks

Reduce repeated parsing, fixture construction and equivalent assertions where the measurements support it. Preserve the existing full test and release paths. The [goal](goal.md) specifies what must pass.

## Baseline at d23b6ad48810fdbe4e73daa12839e2af166c2af4

Default branch `main`. These entries come from the tracked tree. Confirm branch protection, exact checks, timings and the complete local inventory in step 01.

- [.github/workflows/exercises.yml](../../../.github/workflows/exercises.yml) runs on pull_request, push, workflow_dispatch with jobs native, preflight, container. Entry points include `python exercises/test_load.py`, `python exercises/test_runner.py`, `python exercises/run.py --all`, `python3 scripts/plan_preflight.py --all`.

Profile config, fixture and DuckDB build costs across `exercises/test_load.py`, `exercises/test_runner.py`, `exercises/test_container.py` and `exercises/run.py --all`. Load the canonical exercise inventory once per run, keep a seeded read-only source database where possible, and give each mutating exercise an isolated copy.

Keep exercise result and explanation ties to chapter and exercise IDs. Local and container execution, notebook imports and database load coverage have distinct responsibilities. Preserve the current DuckDB pin and both hosted exercise routes.

## Steps

| Step | Evidence | Depends on |
| --- | --- | --- |
| [01-baseline](steps/01-baseline.md) | Test inventory, timing and candidate duplicate list | None |
| [02-reuse](steps/02-reuse.md) | Assertion map, parser counts and fixture isolation | 01-baseline |
| [03-guidance](steps/03-guidance.md) | Maintenance instructions and review decisions | 02-reuse |
| [04-verify](steps/04-verify.md) | Coverage, workflow parity and full gate results | 03-guidance |

## References

- [Ralph runner efficiency](https://github.com/dullroar/ralph-looper/pull/29) and [template efficiency](https://github.com/dullroar/repo-template/pull/13) show fixture reuse, full discovery and verification on the exact candidate.
- [LOS performance](https://github.com/dullroar/reg-driven-los-poc/pull/12) describes the baseline, assertion map and common gate. `compliance_poc` local commit `94da1e6b6530eb492391865dff952a411560dfc6` is the source prototype for counting parses, protecting mutations and refreshing changed input.
- [Ralph review workflow](https://github.com/dullroar/ralph-looper/pull/28) and [template guidance](https://github.com/dullroar/repo-template/pull/12) describe the implementation order, fresh review, decisions and shortcut log.
