# Coverage and pipeline verification

The baseline revision is `67ca546d9d675fa0f2f6765b0541e88170a43f3a`. The fixed implementation and review head is `074ece2c59b7d3612ebb2abd5ccbe9200a5910cb`. The step 04 starting revision is `800d732542eb92cc37b58a3546ea4e2c2431d251`. The [review decision](review.md) records one independent read-only round without material findings. The reviewer did not run the full or hosted gate.

## Coverage and assertion ownership

The [baseline](baseline.md) lists the 33 targets and 962 case IDs. The [assertion map](assertions.md) retains the baseline loader, SQL, notebook, guide and container owners; no assertion was retired. All six paired native logs match all 33 target names and 962 ordered case IDs. The corrected log comparator accounts for a Jupyter warning joined to an output line; it also confirms every baseline loader and runner result label is retained. The local loader ran and passed both CLI comparisons. The hosted and container results below have their own platform and environment boundaries.

Two independent scratch mutations exercised the actual test assertion blocks. Reusing a guide catalog leaked the table created by case G-A; the existing `each guide case gets a fresh database` assertion failed because G-B unexpectedly succeeded. Bypassing the per-invocation inventory snapshot made `inventory reads once for an invocation` fail with two reads; the following new-invocation assertion observed three reads. No tracked code was changed for either probe.

## Local paired runs

Three paired sets ran in alternating order (baseline then candidate, candidate then baseline, baseline then candidate) in the same local Ubuntu/WSL2 environment, Python 3.12.3 and DuckDB Python 2.0.1. Each command passed. The table gives wall seconds for the loader, runner, and `--all` commands and their sum. Preflight and whitespace checks also passed after each set but are not included in the sum.

| Pair | Revision | Loader | Runner | All exercises | Sum |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | baseline | 0.388 | 19.301 | 30.301 | 49.990 |
| 1 | candidate | 0.332 | 17.091 | 26.882 | 44.305 |
| 2 | baseline | 0.335 | 19.818 | 30.585 | 50.738 |
| 2 | candidate | 0.364 | 17.054 | 30.965 | 48.383 |
| 3 | baseline | 0.329 | 20.193 | 32.310 | 52.832 |
| 3 | candidate | 0.344 | 23.914 | 28.318 | 52.576 |

The median sum was 50.738 s baseline and 48.383 s candidate, a 2.355 s reduction (4.6%). Baseline range was 49.990–52.832 s; candidate range was 44.305–52.576 s. Candidate variation overlaps the difference, so these three runs do not establish a stable full-gate speedup. The prototype guide-only result is documented in [reuse](reuse.md). No local measurement predicts hosted timing. Raw output is kept outside Git.

The candidate reference container passed the same 20 tooling assertions and complete exercise route. The tooling command took 15.158 s and the offline full exercise command took 31.088 s. This single container observation verifies its coverage. The 30 book tests, 58 guide tests, 12 preflight tests, data and voice scripts, and context check also passed on the candidate.

The candidate SQL-only trace passed all 33 targets. It called the setup loader 20 times versus 343 at baseline and read 40 setup SQL paths versus 686. The original connection wrapper observed 19 calls because the guide route now opens its separate in-memory catalogs through the seed clone path. Every guide case still gets its own connection. The inventory reader was called once versus 18 at baseline.

## Workflow and hosted checks

The workflow file is unchanged between the baseline and fixed implementation head. Its events, action pins, permissions, OS matrix, commands and absence of deployment/artifact steps are described in [baseline](baseline.md). The five preliminary hosted jobs and their exact checkout are recorded below. No release or deployment was triggered.

## Outstanding evidence

- The step 04 evidence marker records the local plan gate result. The exact archive candidate requires all five current hosted jobs before merge.

## Hosted implementation candidate

[PR #4](https://github.com/dullroar/fuzzy/pull/4) had base `67ca546d9d675fa0f2f6765b0541e88170a43f3a`, implementation head `800d732542eb92cc37b58a3546ea4e2c2431d251` and synthetic candidate `ee4e76f99ab5bcfe773b3f1535c497c688d76d2c`. The candidate had the recorded base and head parents and its tree matched the head tree.

- `.github/workflows/exercises.yml` attempt 1 completed with `container` (success), `native (macos-latest)` (success), `native (ubuntu-latest)` (success), `native (windows-latest)` (success), `preflight` (success). [Actions run](https://github.com/dullroar/fuzzy/actions/runs/49025209564)

The archive update requires an independent exact-head run before merge. The PR keeps that final hosted result and merge record.

All five hosted jobs logged checkout of `ee4e76f99ab5bcfe773b3f1535c497c688d76d2c`. Each native platform and the container reported the same 33 targets and 962 ordered case IDs as baseline. Each native loader reported the same two optional CLI comparisons skipped because the CLI was absent. The container had no such skips. The current branch-rules response matched baseline.
