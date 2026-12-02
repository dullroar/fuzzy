---
id: 59-ci-evidence
status: done
depends_on: [53-ci, 56-build-books]
touches:
  - plans/container-course/records/ci-evidence.md
lane: none
gate: test -s plans/container-course/records/ci-evidence.md && grep -q "^approved-on: " plans/container-course/records/ci-evidence.md
agent: operator
requirements: [R7]
claimed_by: operator
claimed_at: "2026-12-02T13:23:11Z"
evidence: gate passed 2026-12-02 (operator step, driver-verified)
---
# Operator: push the branch, read the CI result for each system, and record it

Only a person with the right to push can do this step. The driver starts no agent.

## Action

- Push the plan branch (the workflow runs on `plan/**`), or open the pull request. Wait for the workflow `exercises`.
- Read the result of the jobs for Linux, macOS, Windows and the container. For a failed job, read the log, find the cause and decide: repair on the plan branch (and run the local gates again), or record the system as "unverified" with the reason.
- Write `plans/container-course/records/ci-evidence.md`: the date, the commit, one line for each system with `pass`, `fail` or `unverified` and the DuckDB and Python versions from the log, and a line `approved-on: <date>`. Do not write a token, an account name or a URL with a secret.

## Done when

- The gate passes: the record exists and has the `approved-on:` line.

## Record

Write the gate command, the result and the date here when the gate passes. If you cannot finish, write what remains under "Resume notes".

## Resume notes

(none)
