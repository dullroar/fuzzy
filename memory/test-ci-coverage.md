---
gist: "Read me when: you change exercise tests, fixture setup or CI coverage."
---
# Exercise test and CI coverage

Before adding an assertion, find its owner by chapter and case ID in `exercises/cases/`, `exercises/course/` or `study-guides/cases/` and the runner tests. Keep distinct boundaries: loader data and CLI parity, SQL results, notebook execution and case logging, and container packaging and isolation. When retiring an assertion, map it to an equally strong retained assertion and update links from every covered requirement and gate. Do not remove a negative case or platform check without that evidence.

`run.py` reads the exercise inventory lazily once per main invocation. It builds a guide seed lazily and gives each guide case an independent in-memory database. Keep the seed private and immutable, close its handles, and use a new seed for a new invocation so changed input is read. Test isolation, failed setup and refresh. Do not apply guide reuse to sequential chapter or course state, notebook kernels, the loader, or standalone runner calls without proving their contracts.

From the repository root, use Python 3.12 with `exercises/env/requirements-notebook.txt` and the `duckdb==` version in `docker/requirements.txt`. Run the full applicable gate:

```sh
python exercises/test_load.py
python exercises/test_runner.py
python exercises/run.py --all
python3 exercises/test_container.py
python3 exercises/container.py exec -- python3 exercises/run.py --all
python3 scripts/plan_preflight.py --all
```

The loader compares Python with the DuckDB CLI for repository and edited data when the CLI is on PATH. A printed skip means that comparison did not run; report it, and check the CLI branch where available. Container tooling checks the pinned CLI and Python packages and container boundaries. Do not treat the local CLI result as a substitute for it.

Record the exact candidate commit and the result of each hosted job: `native (ubuntu-latest)`, `native (macos-latest)`, `native (windows-latest)`, `preflight`, and `container`. Separate missing, stale, skipped, neutral and failed checks from success. Review the fixed candidate with the read-only [review skill](../.agents/skills/review/SKILL.md); carry findings and repairs forward. The [coverage plan](../plans/archive/test-ci-coverage/plan.md) records the baseline and assertion map.
