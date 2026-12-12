# Assertion ownership for reuse

No existing assertion or test is removed or weakened. The baseline case IDs and successful labels are in [baseline](baseline.md). These groups have overlapping inputs but different boundaries, so they remain separate.

| Existing assertion and invariant | Fixture and boundary | Retained assertion and consumers | Evidence |
| --- | --- | --- | --- |
| `test_load.py`: counts, schema, reload, edited CSV and CLI equality | Repository and edited CSV; Python and CLI | All existing checks; native loader, container tooling and image-alone loader | Baseline loader results; candidate gate pending |
| `run.py`: chapter case IDs and expected SQL results | Sequential chapter connection and canonical data | All chapter SQL checks; native and container `--all` | Baseline 455 IDs; candidate gate pending |
| Notebook case IDs and expected SQL results | Fresh kernel, cleared outputs, notebook cell execution and log | All notebook checks; native and container `--all` | Baseline notebook runs; candidate gate pending |
| `run.py`: guide case IDs and expected SQL results | A fresh isolated database for each case | All 324 case checks; native and container `--all`, standalone guide | Six scratch runs produced the same 324 IDs and 14 passes; candidate gate pending |
| `test_runner.py`: each guide case gets a fresh database | One case creates a table, the next expects it absent | Existing failure assertion; native runner | Focused reuse checks passed; outside-sandbox runner passed before the final test simplification; exact candidate gate pending |
| `test_container.py`: pins, read-only mount, working copy, network, image and output | Container runtime and image | All existing checks; container tooling | Baseline labels; candidate gate pending |

New focused assertions in `test_runner.py` verify one successful seed load per invocation, no load for an unknown case, fallback when a temporary directory cannot be allocated, failed-load retry, independent copies and the data directory variable, refreshed data on a new seed, one inventory read in an invocation and a new read on the next invocation. They do not replace the existing loader, runner, notebook, guide or container checks. Negative mutation checks and the complete candidate gate remain to be recorded after review.
