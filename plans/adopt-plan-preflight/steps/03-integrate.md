---
id: 03-integrate
status: done
depends_on: [02-install]
touches:
  - .github/workflows/exercises.yml
  - docs/plan-preflight.md
  - docs/README.md
  - plans/adopt-plan-preflight/steps/03-integrate.md
  - plans/AGENTS.md
lane: none
requirements: [R1]
gate: python3 plans/adopt-plan-preflight/tools/child.py check-integrate && python3 scripts/check_context.py
claimed_by: claude cli-default
claimed_at: "2026-12-09T14:24:53Z"
evidence: gate passed 2026-12-09 (driver-verified)
---

# Run the checker in CI

## Change

- In `.github/workflows/exercises.yml`, run `python3 scripts/plan_preflight.py --all`. Keep all existing triggers, jobs and steps. Pin each new action to a full commit SHA. If you add a checkout step, set `persist-credentials: false` on it. If the file does not exist, create it with `permissions: contents: read`.
- Write `docs/plan-preflight.md`. Give the command `python3 scripts/plan_preflight.py plans/<plan>`. Link it from `docs/README.md` if that file exists.
- Refresh the generated indexes if `scripts/build_indexes.py` exists. If a refresh changes the line endings of a whole file (for example CRLF to LF), write that in the evidence of this step.

## Resume notes

Added a `preflight` job to `exercises.yml` (checkout pinned to the SHA already used in the file, `persist-credentials: false`). Wrote `docs/plan-preflight.md`. Refreshed the indexes: no line-ending change of a whole file. Gate passed.
