# Baseline: fuzzy test and CI coverage

## Scope and controls

Baseline commit: `67ca546d9d675fa0f2f6765b0541e88170a43f3a` (main). The source of the case inventory below is the tracked tree at that commit. Commands run from the repository root unless stated. The tests use scripts and printed case names; they do not expose pytest node IDs or unittest IDs. The hosted output was examined for actual pass and skip labels. Subcases in `run.py` are the case IDs below; the script returns a result for each of 33 targets.

The `exercises` workflow runs on pull requests, pushes to `main` and `plan/**`, and manual dispatch. It has `contents: read`, no job dependencies, artifacts, publish or deployment steps. Its action pins are checkout `11bd71901bbe5b1630ceea73d27597364c9af683` and setup-python `a26af69be951a213d495a4c3e4e4022e16d87065`. Native matrix uses Python 3.12 on ubuntu-latest, macos-latest and windows-latest, `fail-fast: false`; it installs `exercises/env/requirements-notebook.txt`, then pins DuckDB to `docker/requirements.txt` (`2.0.1`). The notebook requirements include the minimal DuckDB requirement plus pandas, ipykernel, jupyterlab, nbformat and nbclient with lower bounds; the container transitive lock is `docker/requirements.txt`. Container CLI pin is `v1.5.6`, distinct from the Python pin.

An authenticated branch query on 2026-12-12 returned `protected: false`, enforcement off, and no required contexts or checks; the branch-rules query returned `[]`. These are observed branch rules, not a claim that later candidate checks may be omitted. Required evidence for this plan includes all applicable hosted jobs at the exact candidate.

## Hosted jobs and timing

Run [49006651389](https://github.com/dullroar/fuzzy/actions/runs/49006651389), attempt 1, was a push to main at the baseline commit. All five jobs completed successfully. Durations are seconds from the Actions job and step timestamps, rounded to whole seconds; zero can mean less than one second. Queue is job creation to start; setup contains Python setup where applicable. Container tooling includes image setup and tests, not a separately timed build. No artifact or deploy stages exist in this workflow.

| Job (check name) | Queue | Checkout | Python setup | Dependency install + pin | Loader | Runner | All exercises | Container tooling | Plan check | Total job |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [container](https://github.com/dullroar/fuzzy/actions/runs/49006651389/job/150735720615) | 2 | 3 | - | - | - | - | 37 | 69 | - | 115 |
| [native (macos-latest)](https://github.com/dullroar/fuzzy/actions/runs/49006651389/job/150735720846) | 3 | 2 | 1 | 28 | 1 | 33 | 42 | - | - | 114 |
| [native (ubuntu-latest)](https://github.com/dullroar/fuzzy/actions/runs/49006651389/job/150735720855) | 2 | 5 | 0 | 21 | 0 | 21 | 28 | - | - | 82 |
| [native (windows-latest)](https://github.com/dullroar/fuzzy/actions/runs/49006651389/job/150735720902) | 2 | 6 | 0 | 59 | 0 | 32 | 45 | - | - | 147 |
| [preflight](https://github.com/dullroar/fuzzy/actions/runs/49006651389/job/150735720905) | 2 | 1 | - | - | - | - | - | - | 0 | 5 |


Hosted native commands, in order: `python exercises/test_load.py`, `python exercises/test_runner.py`, `python exercises/run.py --all`. Preflight: `python3 scripts/plan_preflight.py --all`. Container: `python3 exercises/test_container.py`, then `python3 exercises/container.py exec -- python3 exercises/run.py --all`. The native loader explicitly skipped the CLI comparison for both repository data and edited-copy data on all three OSes because the DuckDB CLI was not on PATH. Container tooling checks CLI/Python versions, imports and loader inside the image; its loader output is captured by the test, so the hosted tooling summary does not show individual CLI comparisons.

## Stable assertion inventory

The following labels are the successful native Ubuntu hosted output through `test_load.py` and `test_runner.py`; they include generated labels, not just literal strings in source. Equivalent jobs also run on macOS and Windows. The two CLI skips are listed above.


```text
ok    customers count
ok    incoming count
ok    postal count
ok    import count
ok    course customer count
ok    course marketing count
ok    customer id unique
ok    zip is text
ok    zip keeps leading zero
ok    incoming zip keeps leading zero
ok    blank is NULL
ok    company-only records
ok    import NULL text is NULL
ok    course NULL spend
ok    state view rows
ok    state view total
ok    state view CA
ok    normalized phone has digits only
ok    normalized view rows
ok    join on full name
ok    unmatched incoming ID 34 (Clive Snedley)
ok    no master record for Clive Snedley
ok    repeat load keeps the count
ok    repeat load keeps the view
ok    reconnect gives the same rows
skip  CLI comparison (repo data): duckdb command not on PATH
ok    edited copy: CA drops by one
ok    edited copy: NJ rises by one
ok    edited copy: same row count
ok    original unchanged
skip  CLI comparison (edited copy): duckdb command not on PATH
ok    01-tables.sql has no 'attach'
ok    01-tables.sql has no 'install'
ok    01-tables.sql has no 'http://'
ok    01-tables.sql has no 'https://'
ok    01-tables.sql has no 'odbc'
ok    02-views.sql has no 'attach'
ok    02-views.sql has no 'install'
ok    02-views.sql has no 'http://'
ok    02-views.sql has no 'https://'
ok    02-views.sql has no 'odbc'
ok    good fixture: SQL and notebook pass
ok    one case by hand
ok    unknown case ID
ok    wrong score fails
ok    order matters unless unordered
ok    NULL is not an empty string
ok    near miss is not a match
ok    expected error that does not happen
ok    different error
ok    SQL error shows the SQL
ok    wrong columns
ok    wrong row count
ok    unknown inventory ID
ok    inventory ID of another notebook
ok    duplicate case ID
ok    case without expectation
ok    case missing from the notebook
ok    unexpected cell error
ok    stale output with broken SQL
ok    stale output does not count as a run
ok    wrong result in a notebook cell
ok    original data gives 72
ok    edited CSV changes the answer
ok    edited CSV gives 71
ok    a caption shows as a table caption
ok    a wrong caption fails
ok    no caption, no caption element
ok    error text matches as a substring, ignoring case
ok    wrong error text fails
ok    a sample file path is relative to the repository root
ok    a missing sample file fails
ok    a guide runs (SQL only)
ok    --show prints the SQL, the rows and the error
ok    no SQL is printed without --show
ok    each guide case gets a fresh database
ok    a missing guide folder fails
ok    a guide folder with no case file fails
ok    an empty case file fails
ok    --guide all fails when one folder fails
ok    --guide all with no guide folder is an error
ok    --course runs any section with a cases.json
ok    --all gives one result line for each unit
ok    missing cases file
ok    missing chapter exits with 1
ok    --all fails when chapters are missing
```


Container tooling successful labels from the first local warm run:


```text
ok   missing docker program: exit 3 and a message
ok   build target exercises
ok   build target book
ok   three parallel builds: all exit 0, none rebuilds
ok   user in the container is not root
ok   duckdb program is v1.5.6
ok   duckdb Python package is 2.0.1
ok   notebook packages import
ok   book target has pandoc, WeasyPrint, pdftotext and DejaVu fonts
ok   exec test_load.py (no network)
ok   exec run.py 05 (no network)
ok   failing inner command gives exit code 7
ok   change in /work/fuzzy is undone by fuzzy-reset
ok   the checkout on the host did not change
ok   the mount at /opt/fuzzy is read-only
ok   working copy is /work/fuzzy and has no .git
ok   --out files are readable and owned by the host user
ok   any user id can read the mount and write the copy
ok   a network call fails without --network
ok   image alone (no mount) runs test_load.py
```


## Case inventory

`--all` discovers chapters 00–14, four course sections and guide folders 01–14: 455 chapter cases, 183 course cases and 324 guide cases, 962 total. Chapters run SQL in chapter order on a shared chapter database, then execute the complete notebook from a fresh kernel with saved outputs cleared and case IDs logged. Course sections have no notebook. Guides run SQL only with a fresh database for every case, and explicitly skip inventory lookup even where case metadata names a notebook. The capstone section opts out of the inventory check. This list retains the exact case IDs and their owning target at the baseline commit.


### Chapters


- `exercises/cases/00/cases.json` (14): `NB00-LIVE`, `NB00-C005-B1`, `NB00-C005-B1-ERR`, `NB00-C005-B2`, `NB00-C005-B3`, `NB00-C006`, `NB00-C008-B1`, `NB00-C008-B2`, `NB00-C008-B3`, `NB00-C008-B4`, `NB00-C010`, `NB00-C010-ERR`, `NB00-C016`, `NB00-C019`

- `exercises/cases/01/cases.json` (38): `NB01-C002`, `NB01-C002-ORD`, `NB01-C005`, `NB01-C005-TIE`, `NB01-C005-FIX`, `NB01-C008`, `NB01-C011`, `NB01-C014`, `NB01-C017`, `NB01-C020`, `NB01-C023`, `NB01-C026`, `NB01-C027`, `NB01-C029`, `NB01-C032`, `NB01-C034`, `NB01-C036`, `NB01-C039`, `NB01-C043`, `NB01-C046`, `NB01-C046-SAME`, `NB01-C049`, `NB01-C052`, `NB01-C055`, `NB01-C055-NULLS`, `NB01-C058`, `NB01-C058-JOIN`, `NB01-C061`, `NB01-C061-FIX`, `NB01-C061-NULLS`, `NB01-C065`, `NB01-C068`, `NB01-C072`, `NB01-C075`, `NB01-C078`, `NB01-C081`, `NB01-C084`, `NB01-C087`

- `exercises/cases/02/cases.json` (61): `NB02-C001-B1`, `NB02-C002`, `NB02-C007`, `NB02-C010`, `NB02-C013`, `NB02-C016`, `NB02-C019`, `NB02-C022`, `NB02-C024`, `NB02-C026`, `NB02-C029`, `NB02-C033`, `NB02-C033-plus`, `NB02-C036`, `NB02-C039`, `NB02-C039-now`, `NB02-C042`, `NB02-C042-unknown`, `NB02-C044-B1`, `NB02-C046`, `NB02-C046-cast`, `NB02-C050`, `NB02-C053`, `NB02-C057`, `NB02-C060`, `NB02-C063`, `NB02-C066`, `NB02-C066-clamp`, `NB02-C069`, `NB02-C072`, `NB02-C075`, `NB02-C078`, `NB02-C081`, `NB02-C084`, `NB02-C087`, `NB02-C090`, `NB02-C094`, `NB02-C098`, `NB02-C101`, `NB02-C104`, `NB02-C107`, `NB02-C107-native`, `NB02-C109`, `NB02-C112`, `NB02-C115`, `NB02-C118`, `NB02-C118-native`, `NB02-C120`, `NB02-C125`, `NB02-C129`, `NB02-C133`, `NB02-C136`, `NB02-C139`, `NB02-C142`, `NB02-C146`, `NB02-C149`, `NB02-C153`, `NB02-C155`, `NB02-C158`, `NB02-C161`, `NB02-C164`

- `exercises/cases/03/cases.json` (18): `NB03-C004`, `NB03-C007`, `NB03-C009-B1`, `NB03-C011`, `NB03-C011-other-lengths`, `NB03-C014`, `NB03-C017`, `NB03-C017-compare`, `NB03-C020`, `NB03-C023`, `NB03-C026`, `NB03-C026-reference`, `NB03-C031`, `NB03-C035`, `NB03-C039`, `NB03-C043-B1`, `NB03-C045`, `NB03-C045-mixed-case`

- `exercises/cases/04/cases.json` (16): `NB04-C003`, `NB04-C006`, `NB04-C009`, `NB04-C012`, `NB04-C012-CS`, `NB04-C015`, `NB04-C018`, `NB04-C025`, `NB04-C028`, `NB04-C031`, `NB04-C035`, `NB04-C023-STATE`, `NB04-C023-NAME`, `NB04-C025-ZERO`, `NB04-C031-LOSS`, `NB04-C031-CA`

- `exercises/cases/05/cases.json` (11): `NB05-C002`, `NB05-C002-gmail`, `NB05-C002-domain`, `NB05-C005`, `NB05-C005-missing`, `NB05-C008`, `NB05-C011`, `NB05-C011-variants`, `NB05-C011-trim`, `NB05-C014`, `NB05-C014-null`

- `exercises/cases/06/cases.json` (18): `NB06-C002`, `NB06-C002-case`, `NB06-C002-formats`, `NB06-C002-zero`, `NB06-C002-ext`, `NB06-C005`, `NB06-C008`, `NB06-C008-ten`, `NB06-C011`, `NB06-C011-readings`, `NB06-C014`, `NB06-C017`, `NB06-C017-ids`, `NB06-C017-shared`, `NB06-C014-suffix`, `NB06-C022`, `NB06-C022-false`, `NB06-C024-B1`

- `exercises/cases/07/cases.json` (21): `NB07-C002`, `NB07-C002-time`, `NB07-C005`, `NB07-C008`, `NB07-C011`, `NB07-C011-other-day`, `NB07-C014`, `NB07-C014-cast`, `NB07-C017`, `NB07-C019`, `NB07-C019-null`, `NB07-C019-formats`, `NB07-C022`, `NB07-C025`, `NB07-C025-boundary`, `NB07-C028`, `NB07-C028-pivot`, `NB07-C028-cast`, `NB07-C031`, `NB07-C034-order`, `NB07-C034`

- `exercises/cases/08/cases.json` (43): `NB08-C001-B1`, `NB08-C001-B1-load`, `NB08-C001-B1-null`, `NB08-C001-B1-bytes`, `NB08-C001-F1`, `NB08-C001-F2`, `NB08-C001-F1-zero`, `NB08-C003`, `NB08-C003-chars`, `NB08-C003-kinds`, `NB08-C006`, `NB08-C009`, `NB08-C009-trim`, `NB08-C012`, `NB08-C012-count`, `NB08-C012-embedded`, `NB08-C012-kinds`, `NB08-C016`, `NB08-C016-lot`, `NB08-C019`, `NB08-C022`, `NB08-C025`, `NB08-C026`, `NB08-C028`, `NB08-C028-insert`, `NB08-C029`, `NB08-C029-insert`, `NB08-C032`, `NB08-C035`, `NB08-C038`, `NB08-C040`, `NB08-C043`, `NB08-C046`, `NB08-C047`, `NB08-C050`, `NB08-C053`, `NB08-C055`, `NB08-C056`, `NB08-C056-good`, `NB08-C058`, `NB08-C061`, `NB08-C061-empty`, `NB08-C064`

- `exercises/cases/09/cases.json` (33): `NB09-C002`, `NB09-C005`, `NB09-C006`, `NB09-C008`, `NB09-C009`, `NB09-C011`, `NB09-C011-bad`, `NB09-C011-safe`, `NB09-C014-B2`, `NB09-C014-B2-original`, `NB09-C015`, `NB09-C018`, `NB09-C020`, `NB09-C021`, `NB09-C023`, `NB09-C023-split`, `NB09-C026`, `NB09-C026-split`, `NB09-C028-B1`, `NB09-C028-B2`, `NB09-C029`, `NB09-C031-B1`, `NB09-C031-B2`, `NB09-C032`, `NB09-C032-split`, `NB09-C035`, `NB09-C040`, `NB09-C042`, `NB09-C044`, `NB09-C046`, `NB09-C048`, `NB09-C048-comma`, `NB09-C051`

- `exercises/cases/10/cases.json` (55): `NB10-C002`, `NB10-C005`, `NB10-C008`, `NB10-C009`, `NB10-C011`, `NB10-C012`, `NB10-C014`, `NB10-C014-exact`, `NB10-C017`, `NB10-C018`, `NB10-C020`, `NB10-C023`, `NB10-C024`, `NB10-C024-check`, `NB10-C026`, `NB10-C027`, `NB10-C029`, `NB10-C030`, `NB10-C032`, `NB10-C033`, `NB10-C035`, `NB10-C035-nearmiss`, `NB10-C035-ties`, `NB10-C040`, `NB10-C044`, `NB10-C045`, `NB10-C047`, `NB10-C047-w1`, `NB10-C047-w5`, `NB10-C047-w10`, `NB10-C050`, `NB10-C051`, `NB10-C052`, `NB10-C053`, `NB10-C055`, `NB10-C055-dups`, `NB10-C055-twelve`, `NB10-C060`, `NB10-C063`, `NB10-C066`, `NB10-C069`, `NB10-C072`, `NB10-C074`, `NB10-C077`, `NB10-C078`, `NB10-C081`, `NB10-C085`, `NB10-C088`, `NB10-C090`, `NB10-C092`, `NB10-C095`, `NB10-C098`, `NB10-C101`, `NB10-C090-zip`, `NB10-C090-zipbug`

- `exercises/cases/11/cases.json` (25): `NB11-C006`, `NB11-C008`, `NB11-C009`, `NB11-C011`, `NB11-C014`, `NB11-C014-measure`, `NB11-C014-tripwire`, `NB11-C014-copy`, `NB11-C014-copy-bad`, `NB11-C014-copy-measure`, `NB11-C014-customer-measure`, `NB11-C014-customer-copy`, `NB11-C014-customer-copy-bad`, `NB11-C014-customer-copy-measure`, `NB11-C024`, `NB11-C026`, `NB11-C031`, `NB11-C034`, `NB11-C037`, `NB11-C044`, `NB11-C046`, `NB11-C048`, `NB11-C050`, `NB11-C053`, `NB11-C053-check`

- `exercises/cases/12/cases.json` (36): `NB12-C004`, `NB12-C008`, `NB12-C011`, `NB12-C014`, `NB12-C018`, `NB12-C021`, `NB12-C024`, `NB12-C027`, `NB12-C030`, `NB12-C033`, `NB12-C034`, `NB12-C036`, `NB12-C037`, `NB12-C039`, `NB12-C042`, `NB12-C042-lost`, `NB12-C042-total`, `NB12-C045`, `NB12-C046`, `NB12-C048`, `NB12-C050`, `NB12-C053`, `NB12-C055`, `NB12-C059`, `NB12-C064`, `NB12-C067`, `NB12-C070`, `NB12-C067-imports`, `NB12-V-pairs`, `NB12-V-known`, `NB12-V-ambiguous`, `NB12-V-unmatched`, `NB12-V-verdict`, `NB12-V-summary`, `NB12-V-edit`, `NB12-V-edit-check`

- `exercises/cases/13/cases.json` (51): `NB13-C002`, `NB13-C004`, `NB13-C006`, `NB13-C008`, `NB13-C011`, `NB13-C013`, `NB13-C016`, `NB13-C013-first`, `NB13-C013-missing`, `NB13-C020`, `NB13-C022`, `NB13-C024`, `NB13-C026`, `NB13-C028`, `NB13-C031`, `NB13-C034`, `NB13-C031-missing`, `NB13-C031-error`, `NB13-C037-B3`, `NB13-C037-B4`, `NB13-C037-B6`, `NB13-C037-B7`, `NB13-C037-B7-case`, `NB13-C037-B9`, `NB13-C039`, `NB13-C039-bug`, `NB13-C039-table`, `NB13-C039-fixed`, `NB13-C042`, `NB13-C044`, `NB13-C046`, `NB13-C049`, `NB13-C050`, `NB13-C053`, `NB13-C056`, `NB13-C059`, `NB13-C059-comma`, `NB13-C062`, `NB13-C065`, `NB13-C066`, `NB13-C068`, `NB13-C068-escape`, `NB13-C071`, `NB13-C073`, `NB13-C076`, `NB13-C076-zero`, `NB13-C079`, `NB13-C079-artifacts`, `NB13-C082`, `NB13-C083`, `NB13-C084`

- `exercises/cases/14/cases.json` (15): `NB14-C002`, `NB14-C005`, `NB14-C008`, `NB14-C011`, `NB14-C014`, `NB14-C002-objects`, `NB14-Customer-columns`, `NB14-NormalizedCustomer-columns`, `NB14-PotentialMatches-columns`, `NB14-CustomerCountByState-columns`, `NB14-PostalAbbreviations-columns`, `NB14-counts`, `NB14-C006-phone`, `NB14-C012-zero`, `NB14-C012-top`

### Course


- `exercises/course/capstone/cases.json` (19): `A18-00`, `A18-01`, `A18-02`, `A18-03`, `B18-00`, `B18-01`, `B18-02`, `B18-03`, `B18-04`, `B18-05`, `B18-06`, `B18-07`, `B18-08`, `B18-09`, `B18-10`, `CAP-00`, `CAP-01`, `CAP-02`, `CAP-03`

- `exercises/course/generated/cases.json` (32): `X16-00`, `X16-01`, `X16-02`, `G17-00`, `G17-01`, `G17-02`, `G17a-00`, `G17a-01`, `G17a-02`, `G17a-03`, `G17a-04`, `G17b-00`, `G17b-01`, `G17b-02`, `G17b-03`, `G17c-00`, `G17c-01`, `G17c-02`, `G17c-03`, `G17c-04`, `G17c-05`, `G17c-06`, `G17c-07`, `G17c-08`, `G17c-09`, `G17c-10`, `A16-00`, `A17-00`, `B16-00`, `B16-01`, `B17-00`, `B17-01`

- `exercises/course/matching/cases.json` (66): `D09-00`, `D09-01`, `D10-00`, `D10-01`, `D10-02`, `D10-03`, `D11-00`, `D11-01`, `D11-02`, `D11-03`, `D12-00`, `D12-01`, `D12-02`, `D12-03`, `D12-04`, `D12-05`, `D12-06`, `D12-07`, `D13-00`, `D13-01`, `D14-00`, `D14-01`, `D14-02`, `D14-03`, `D15-00`, `D15-01`, `D15-02`, `D15-03`, `A09-00`, `A10-00`, `A11-00`, `A11-01`, `A12-00`, `A12-01`, `A12-02`, `A14-00`, `A14-01`, `A15-00`, `A15-01`, `A15-02`, `B09-00`, `B09-01`, `B09-02`, `B10-00`, `B10-01`, `B11-00`, `B11-01`, `B11-02`, `B12-00`, `B12-01`, `B12-02`, `B12-03`, `B12-04`, `B12-05`, `B12-06`, `B12-07`, `B13-00`, `B14-00`, `B14-01`, `B14-02`, `B14-03`, `B15-00`, `B15-01`, `B15-02`, `B15-03`, `B15-04`

- `exercises/course/review/cases.json` (66): `S00-00`, `S00-01`, `S00-02`, `S00-04`, `S00-06`, `S00-08`, `R01-00`, `R01-01`, `R01-02`, `R01-03`, `R01-04`, `R01-05`, `R02-00`, `R02-01`, `R02-02`, `R03-00`, `R03-01`, `R04-00`, `R04-01`, `R04-02`, `R04-03`, `R04-04`, `R04-05`, `R05-00`, `R05-01`, `R05-02`, `R05-03`, `R05-04`, `R06-00`, `R06-01`, `R06-02`, `R06-03`, `R06-04`, `R07-00`, `R07-01`, `R07-02`, `R07-03`, `R08-00`, `R08-01`, `R08-02`, `R08-03`, `A00-00`, `A00-01`, `A00-02`, `A00-04`, `A00-06`, `A00-08`, `A02-00`, `A02-01`, `A04-00`, `A08-01`, `B02-00`, `B02-01`, `B02-02`, `B02-03`, `B02-04`, `B04-00`, `B04-01`, `B04-02`, `B04-03`, `B04-04`, `B08-01`, `B08-02`, `B08-03`, `B08-04`, `B08-05`

### Study guides


- `study-guides/cases/01/cases.json` (24): `SG01-TRACE-NULLS`, `SG01-TRACE-EQ`, `SG01-TRACE-ON`, `SG01-TRACE-NDF`, `SG01-TRACE-CANDIDATES`, `SG01-TRACE-COMPANY`, `SG01-SC1-CANDIDATES`, `SG01-COUNT-EQ`, `SG01-COUNT-NDF`, `SG01-COUNT-NDF-FALSE`, `SG01-COUNT-NDF-COMPANY`, `SG01-EX1-TIE`, `SG01-EX1-AZ`, `SG01-EX2-EDITED`, `SG01-EX2-TOTAL`, `SG01-EX3-PAIRS`, `SG01-EX4-NULLS-FIRST`, `SG01-EX4-DEFAULT`, `SG01-FM-LIMIT-COUNT`, `SG01-FM-TIE`, `SG01-FM-NULL-EQ`, `SG01-FM-NULL-ORDER`, `SG01-FM-THREE-NULLS`, `SG01-FM-ANSI-NULLS`

- `study-guides/cases/02/cases.json` (20): `SG02-TRACE-ZIP-STAGING`, `SG02-TRACE-ADDR-REPLACE`, `SG02-TRACE-ADDR-UPPER`, `SG02-TRACE-ZIP-CRM`, `SG02-TRACE-ZIP-EQ`, `SG02-TRACE-PHONE-EQ`, `SG02-TRACE-PHONE-COALESCE`, `SG02-TRACE-DECISION`, `SG02-COUNT-STRICT`, `SG02-COUNT-CLEAN`, `SG02-COUNT-CLEAN-NAMES`, `SG02-EX1-NO-UPPER`, `SG02-EX2-CSV-SPACE`, `SG02-EX3-NULL-JOIN`, `SG02-EX4-ORDER`, `SG02-FM-NULL-EQ`, `SG02-FM-NULL-FUNC`, `SG02-FM-NEG-LEFT`, `SG02-FM-ZIP-CLEAN`, `SG02-FM-STAGING-NULL-ZIP`

- `study-guides/cases/03/cases.json` (16): `SG03-TRACE-RAW`, `SG03-TRACE-CUT`, `SG03-TRACE-TRANSLATE`, `SG03-TRACE-REPLACE`, `SG03-TRACE-DECIDE`, `SG03-PAIRS-COUNT`, `SG03-PAIRS-NORM-ONLY`, `SG03-PAIRS-SOUNDEX-ONLY`, `SG03-NO-COMMA`, `SG03-CSV-EDIT`, `SG03-WHOLE-FIELD`, `SG03-REORDER`, `SG03-SOUNDEX-MACRO`, `SG03-LEFT-NEGATIVE`, `SG03-FIRST-WORD-LOSS`, `SG03-SOUNDEX-FALSE`

- `study-guides/cases/04/cases.json` (23): `SG04-TRACE-ADDR`, `SG04-TRACE-ZIP5`, `SG04-TRACE-LEFT10`, `SG04-TRACE-NORM`, `SG04-TRACE-DECISION`, `SG04-COUNT-STRICT`, `SG04-COUNT-PREFIX`, `SG04-COUNT-NORM`, `SG04-COUNT-ANY-STRICT`, `SG04-COUNT-ANY-PREFIX`, `SG04-COUNT-ANY-NORM`, `SG04-EX1-LEN12`, `SG04-EX1-LEN13`, `SG04-EX2-MISS`, `SG04-EX3-FALSE`, `SG04-EX3-NORM`, `SG04-EX4-ZERO`, `SG04-FM-PLUS4`, `SG04-FM-CANADA`, `SG04-FM-LIKE`, `SG04-FM-ILIKE`, `SG04-FM-NAIVE`, `SG04-FM-STATE`

- `study-guides/cases/05/cases.json` (22): `SG05-TRACE-EQ`, `SG05-TRACE-PARTS`, `SG05-TRACE-STRIP`, `SG05-TRACE-LOCAL`, `SG05-TRACE-DECISION`, `SG05-TRACE-NOVALID`, `SG05-COUNT-STRICT`, `SG05-COUNT-STRIP`, `SG05-COUNT-STRIP-VALID`, `SG05-COUNT-LOCAL`, `SG05-COUNT-LOWTRIM`, `SG05-COUNT-GAIN`, `SG05-EX1-EDIT`, `SG05-EX2-DOMAIN`, `SG05-EX3-NULL`, `SG05-EX4-IN`, `SG05-FM-DOMAIN`, `SG05-FM-NULL`, `SG05-FM-PERIODS`, `SG05-FM-CASE`, `SG05-FM-INVALID`, `SG05-FM-FANOUT`

- `study-guides/cases/06/cases.json` (25): `SG06-TRACE-RAW`, `SG06-TRACE-DIGITS`, `SG06-TRACE-LEN`, `SG06-TRACE-RIGHT7`, `SG06-TRACE-DECISION`, `SG06-COUNT-STRICT`, `SG06-COUNT-DIGITS`, `SG06-COUNT-RIGHT7`, `SG06-COUNT-STRICT-NAME`, `SG06-COUNT-DIGITS-NAME`, `SG06-COUNT-RIGHT7-NAME`, `SG06-COUNT-EXTRA`, `SG06-EX1-PLUS1`, `SG06-EX1-FIX`, `SG06-EX2-FALSE`, `SG06-EX2-AREA`, `SG06-EX3-EQUAL`, `SG06-EX3-LEFT10`, `SG06-EX3-EXT`, `SG06-EX4-ZERO`, `SG06-FM-LAST4`, `SG06-FM-CASE`, `SG06-FM-SUFFIX`, `SG06-FM-TEN`, `SG06-FM-CLEAN`

- `study-guides/cases/07/cases.json` (23): `SG07-TRACE-RAW`, `SG07-TRACE-PARSE`, `SG07-TRACE-TIME`, `SG07-TRACE-DATE`, `SG07-TRACE-DECISION`, `SG07-COUNT-WHOLE`, `SG07-COUNT-ONE`, `SG07-COUNT-ANY`, `SG07-COUNT-INVALID`, `SG07-COUNT-FALSE`, `SG07-EX1-MIDNIGHT`, `SG07-EX2-FIXED`, `SG07-EX2-SWAP`, `SG07-EX2-SWAPREAD`, `SG07-EX3-PIVOT`, `SG07-EX3-SHIFT`, `SG07-EX4-AGE`, `SG07-FM-NULL`, `SG07-FM-CAST`, `SG07-FM-PIVOT`, `SG07-FM-BOUNDARY`, `SG07-FM-ORDER`, `SG07-FM-INVALID`

- `study-guides/cases/08/cases.json` (22): `SG08-TRACE-EQ`, `SG08-TRACE-LEN`, `SG08-TRACE-CODE`, `SG08-TRACE-TRIM`, `SG08-TRACE-FIX`, `SG08-TRACE-DECISION`, `SG08-COUNT-STRICT`, `SG08-COUNT-TRIM`, `SG08-COUNT-TRANSLATE`, `SG08-COUNT-SPACES`, `SG08-EX1-KINDS`, `SG08-EX2-STRICT`, `SG08-EX2-FIX`, `SG08-EX3-APOS`, `SG08-EX4-ZERO`, `SG08-EX5-NULLSTR`, `SG08-FM-TRIM`, `SG08-FM-NULLTEXT`, `SG08-FM-COLLATION`, `SG08-FM-CLASH`, `SG08-FM-SPACES`, `SG08-FM-CLEAN`

- `study-guides/cases/09/cases.json` (21): `SG09-TRACE-NAME`, `SG09-TRACE-SUFFIX`, `SG09-TRACE-ZIP`, `SG09-TRACE-EMAIL`, `SG09-TRACE-PHONE`, `SG09-TRACE-DECISION`, `SG09-COUNT-NAME`, `SG09-COUNT-ZIP`, `SG09-COUNT-NOREJECT`, `SG09-COUNT-ALLCONFIRM`, `SG09-EX1-REJECT`, `SG09-EX2-BEFORE`, `SG09-EX2-AFTER`, `SG09-EX3-NULL`, `SG09-EX4-SUFFIX`, `SG09-FM-NULL`, `SG09-FM-SPLIT`, `SG09-FM-CAST`, `SG09-FM-ZIP4`, `SG09-FM-SHARED`, `SG09-FM-TYPO`

- `study-guides/cases/10/cases.json` (26): `SG10-TRACE-LAST`, `SG10-TRACE-FIRST`, `SG10-TRACE-ADDR`, `SG10-TRACE-ZIP`, `SG10-TRACE-PHONE`, `SG10-TRACE-SUM`, `SG10-TRACE-DECISION`, `SG10-CMP-TRUTH`, `SG10-CMP-DIST`, `SG10-CMP-STRICT`, `SG10-CMP-T4`, `SG10-EX1-T3`, `SG10-EX1-T2`, `SG10-EX2-W5`, `SG10-EX2-HOUSE`, `SG10-EX2-W1`, `SG10-EX3-BEFORE`, `SG10-EX3-AFTER`, `SG10-EX3-REASONS`, `SG10-EX4-MIX`, `SG10-EX4-SOURCES`, `SG10-FM-NULL`, `SG10-FM-COMPANY`, `SG10-FM-ZIPCUT`, `SG10-FM-GAP`, `SG10-SC1-ZURCHER`

- `study-guides/cases/11/cases.json` (21): `SG11-TRACE-ZIP`, `SG11-TRACE-LEN`, `SG11-TRACE-REGEX`, `SG11-TRACE-TEST`, `SG11-TRACE-MEASURE`, `SG11-TRACE-DECISION`, `SG11-COUNT-BLANK`, `SG11-COUNT-FILTER`, `SG11-COUNT-MEASURE`, `SG11-EX1-NOD`, `SG11-EX2-DIRTY`, `SG11-EX2-FIXED`, `SG11-EX3-STATE`, `SG11-EX4-NULLZIP`, `SG11-EX5-AREA`, `SG11-FM-NULL`, `SG11-FM-SHAPE`, `SG11-FM-ANCHOR`, `SG11-FM-CLEAN`, `SG11-FM-NOEMAIL`, `SG11-SC3-BIRTH`

- `study-guides/cases/12/cases.json` (27): `SG12-TRACE-ADDR-RAW`, `SG12-TRACE-ADDR`, `SG12-TRACE-ZIP`, `SG12-TRACE-COMPANY`, `SG12-TRACE-NAME`, `SG12-TRACE-PHONE`, `SG12-TRACE-EMAIL`, `SG12-TRACE-SCORE`, `SG12-TRACE-DECISION`, `SG12-COUNT-STRICT`, `SG12-COUNT-OR`, `SG12-COUNT-LIGHT`, `SG12-COUNT-NORM`, `SG12-COUNT-SCORE`, `SG12-EX1-LEFT13`, `SG12-EX2-ORIG`, `SG12-EX2-EDIT`, `SG12-EX2-SCORE`, `SG12-EX3-ZIP`, `SG12-EX4-NULLS`, `SG12-EX5-FIXED`, `SG12-FM-NULL`, `SG12-FM-LOST`, `SG12-FM-STRPOS`, `SG12-FM-TIE`, `SG12-FM-DUP`, `SG12-FM-FILTER`

- `study-guides/cases/13/cases.json` (24): `SG13-TRACE-RAW`, `SG13-TRACE-UNESC`, `SG13-TRACE-REPLACE`, `SG13-TRACE-ESC`, `SG13-TRACE-COMPANY`, `SG13-TRACE-STATEMENT`, `SG13-TRACE-ROUNDTRIP`, `SG13-TRACE-UNESC-RUN`, `SG13-COUNT-HAND`, `SG13-COUNT-GEN`, `SG13-COUNT-SUBSTR`, `SG13-EX1-ORIG`, `SG13-EX1-EDIT`, `SG13-EX2-NULLS`, `SG13-EX3-DISTINCT`, `SG13-EX4-CASE`, `SG13-EX5-JSONPATH`, `SG13-FM-QUOTE`, `SG13-FM-NULL`, `SG13-FM-UNDERSCORE`, `SG13-FM-XML`, `SG13-FM-JSON-MISSING`, `SG13-FM-JSON-ERROR`, `SG13-FM-COMMA`

- `study-guides/cases/14/cases.json` (30): `SG14-TRACE-KEY`, `SG14-TRACE-ZIP`, `SG14-TRACE-ADDR`, `SG14-TRACE-PHONE-RAW`, `SG14-TRACE-PHONE-CLEAN`, `SG14-TRACE-COMPANY`, `SG14-TRACE-EMAIL`, `SG14-TRACE-SCORE`, `SG14-COUNT-RAW-PHONE`, `SG14-COUNT-VIEW-RAW`, `SG14-COUNT-VIEW-CLEAN`, `SG14-COUNT-EMAIL`, `SG14-COUNT-COMPANY-EQ`, `SG14-COUNT-COMPANY-NDF`, `SG14-EX1-ORIG`, `SG14-EX1-EDIT`, `SG14-EX1-PARENS`, `SG14-EX2-NDF`, `SG14-EX2-EQ`, `SG14-EX3-NOTIN`, `SG14-EX3-NOTEXISTS`, `SG14-EX4-COUNTRY-RAW`, `SG14-EX4-COUNTRY-CLEAN`, `SG14-EX5-STATES`, `SG14-FM-NULLJOIN`, `SG14-FM-NOTIN-NULL`, `SG14-FM-CASE`, `SG14-FM-NOKEY`, `SG14-FM-COUNTRY-IMPORT`, `SG14-FM-ZERO-TOTAL`


## Other local and manual surfaces

These are tracked entry points, not additional hosted jobs: `exercises/check_ci.py`, `check_inventory.py`, `check_voice.py`, `check_voice_record.py`, `test_check_voice.py`, `test_data.py`, `test_bundle.py`, `check_book.py` (including `--static`), and the four `exercises/course/*/check_files.py` scripts. Data and case generators include `test_data.py --write`, `course/matching/build_cases.py`, `course/capstone/build_cases.py`, and `course/capstone/build_data.py`. Full `check_book.py` invokes loader, all notebooks and a clean-copy book build; `test_bundle.py` invokes the container for the student labs. These paths have separate inputs and assertion ownership and cannot be inferred to pass from the hosted job alone. `tests/test_plan_preflight.py` tests the preflight checker; it is distinct from the hosted preflight command.

## Candidate reuse and ownership

1. `run_cases_file` reads the inventory TSV once for every inventoried chapter and course target, while `main --all` knows its full target list. A per-invocation validated snapshot, passed explicitly to each applicable call, could eliminate repeat parsing. Preserve standalone `run_cases_file` behavior, `inventory=None`, `inventoried: false`, missing/changed input behavior, and custom root/file selection. Avoid process-global stale caches; exercise change detection, mutation protection and worker isolation. Notebook kernels have separate processes and parse their own cases files; cross-process reuse is not automatic.
2. Each guide case calls `connect`, reloads all setup SQL and CSV, and runs section setup afresh. A read-only seed plus an isolated copy per case may reduce cost only if copied catalogs, views, variables, macros, paths and all state match a fresh load, including overridden `data_dir` and failure paths. Measure copy and cleanup costs. Chapter and course cases share one connection in sequence, and some mutate state; giving each a fresh copy would change behavior. Notebook `start` loads its own data in a separate kernel. Keep the original loader tests for CSV edits and reload semantics.
3. SQL execution and notebook execution use the same case expectations, but the latter also proves cell placement, fresh-kernel execution, no saved-output reliance and case logging. Native and container executions cover different OS, packaging, mount, network and CLI boundaries. Treat apparent repeated assertions as candidates only; retain both until an explicit invariant/input/effect/environment and requirement/caller map proves equivalent ownership. No assertion is retired by this baseline.
4. `container.py` hashes its declared Docker and requirements inputs to select images, tests cache hits and uses a read-only checkout mount with a writable working copy. Those checks own build and isolation behavior; image reuse and fixture reuse are separate concerns.

## Local container repeats

Three serial warm runs used the same checkout and cached image, before this record was created. Each tooling run and each offline mounted full exercise run exited successfully; each full run reported all 33 targets passed. The observed command wall seconds were:

| Repeat | `python3 exercises/test_container.py` | `python3 exercises/container.py exec -- python3 exercises/run.py --all` |
| --- | ---: | ---: |
| 1 | 14.412 | 31.997 |
| 2 | 12.954 | 32.766 |
| 3 | 14.241 | 34.507 |

The tooling output reports both `exercises` and `book` targets already up to date. These are warm-cache measurements. Preparation also found an existing image: no cold image build was measured. Raw output remains outside Git.

## Local native repeats and setup

The local runner was Ubuntu 24.04.5 LTS on x86_64 WSL2, Linux `6.6.87.2-microsoft-standard-WSL2`. A detached checkout at the same baseline commit was used for native runs so that the record did not change their input. Python was 3.12.3; DuckDB Python 2.0.1, nbformat 5.11.1, nbclient 0.11.0 and PyYAML 6.0.4. The local DuckDB CLI was v1.5.6; both loader CLI comparisons ran and passed. The fresh environment dependency installation took 39.781 seconds. It is a setup measurement, not an uncached download or a cold container build measurement.

Each command ran from the checkout root. Three serial runs passed each loader and runner check and all 33 targets in `--all`:

| Repeat | `python exercises/test_load.py` | `python exercises/test_runner.py` | `python exercises/run.py --all` |
| --- | ---: | ---: | ---: |
| 1 | 0.435 s | 24.835 s | 40.560 s |
| 2 | 0.325 s | 23.285 s | 41.929 s |
| 3 | 0.333 s | 23.973 s | 41.237 s |

These are warm command wall times with the same input, not a substitute for the hosted OS matrix. Raw command logs and profiling output remain outside Git.

## SQL-only profiling

An instrumented `--all --sql-only` run passed all 33 targets. It recorded 343 calls to `connect` (8.734 s inclusive), including 343 calls to `load` (5.177 s inclusive), and 343 calls to discover setup files (0.017 s, 686 paths returned). It recorded 18 inventory reads (7.472 ms total), 18 inventory checks (0.124 ms total), and 33 case-file parses and validations (9.797 ms total). Timings are inclusive and must not be summed. This trace excludes notebook kernel startup and does not separately time hashing, subprocess startup or the individual validation and parse components. The count and timing are specific to this instrumented run, not averages.

The 324 fresh guide-case databases dominate the connection count. The measured inventory parsing is small relative to database connection and load costs. First assess a seeded, isolated database copy against fresh-load semantics and measure its cost; do not assume a copy is equivalent or worthwhile. The inventory snapshot remains a correctness and maintenance goal, but its expected speed gain is small on this baseline.

## Evidence limits

No cold container image build was measured: preparation and all three container gates hit the image cache. No isolated end-to-end timings for hashing, subprocess starts, notebook kernels or parser validation alone were collected. The SQL-only trace does not establish those costs. Additional local manual checks, including a full book build and bundle tests, have not been run as part of these hosted-command repeats. No publish or deploy event was invoked.

A separate baseline check passed the 30 book tooling unit tests, 58 study-guide checks, 12 plan-preflight tests, `exercises/test_data.py`, `exercises/test_check_voice.py`, and `scripts/check_context.py`. These manual checks are separate from the hosted exercise matrix.
