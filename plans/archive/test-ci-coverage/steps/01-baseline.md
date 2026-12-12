---
id: 01-baseline
status: done
depends_on: []
touches:
  - "plans/test-ci-coverage/records/baseline.md"
lane: none
gate: "test -s plans/test-ci-coverage/records/baseline.md && python3 scripts/plan_preflight.py --all"
requirements: [R1]
evidence: "Exact 67ca546: five hosted jobs passed including the three-OS matrix and container. Three native and three container local gates passed all 33 targets and 962 logical cases; hosted native CLI comparisons retain two documented skips. SQL profile counted 343 independent connects at 8.734 s, with 324 fresh guide cases, and 18 canonical inventory reads at 7.472 ms. Manual book, guide, data, voice, preflight and context checks passed."
---

# Measure the complete current gate

Record the tested commit, runner/OS, runtime versions, tool and lock pins, working directories, commands and exact check names. Include test node IDs or unittest IDs, parameter cases, subtests, skips and reasons. If a runner has no collection mode, record stable cases from its runner output. List the current hosted jobs and the exact branch rules using an authenticated read-only query. Distinguish hosted required jobs from local and manual jobs.

Run the applicable full suite and representative entry points three times on identical input. Record cold setup and warm measurements separately. For Actions, record queue, checkout, dependency setup, test and artifact/deploy stages separately. Read existing logs for deploy evidence. Leave live publish and deploy events to their regular authorized workflow.

Profile config, fixture and DuckDB build costs across `exercises/test_load.py`, `exercises/test_runner.py`, `exercises/test_container.py` and `exercises/run.py --all`. Load the canonical exercise inventory once per run, keep a seeded read-only source database where possible, and give each mutating exercise an isolated copy.

Trace callers and measure reads, parses, validation, hashing, setup and subprocess starts. List candidate duplicate assertions by covered invariant, input, observable effect, layer and execution environment. Record the unchanged baseline paths and any commands that could not run. Use this inventory to narrow step 02 and amend any missing paths before starting it.
