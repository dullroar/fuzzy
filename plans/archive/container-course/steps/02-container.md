---
id: 02-container
status: done
depends_on: []
touches:
  - docker/*
  - .dockerignore
  - exercises/container.py
  - exercises/test_container.py
lane: none
gate: python3 exercises/test_container.py
requirements: [R1]
claimed_by: claude sonnet
claimed_at: "2026-12-02T00:49:11Z"
evidence: gate passed 2026-12-02 (driver-verified)
---
# Build the container and the command that runs things in it

Read `spec.md` R1 and `exercises/README.md` first. `exercises/verification.md` records the DuckDB versions that are verified now.

## Change

- `docker/Dockerfile`: one file with two build targets.
  - `exercises`: a small Linux base image with Python, the `duckdb` Python package, the `duckdb` command line program, and the notebook packages of `exercises/env/requirements-notebook.txt`. Pin each version (base image tag, Python packages in `docker/requirements.txt`, the DuckDB program by version and checksum). Pin the DuckDB versions that `exercises/verification.md` records, so that the cases give the same results as now.
  - `book`: starts from `exercises` and adds pandoc, WeasyPrint and the fonts they need. Step `05-book-kit` can add more.
  - A user `reader` that is not root, with the home directory `/home/reader`.
  - The image holds a copy of the repository at `/opt/fuzzy` (use `.dockerignore` to keep `.git`, `_build`, virtual environments and the six book files out). At start, the entry point copies `/opt/fuzzy` to the writable folder `/work/fuzzy` if it is not there, and the working directory is `/work/fuzzy`.
  - Two commands on `PATH` in the image: `fuzzy-reset` (make `/work/fuzzy` equal to `/opt/fuzzy` again) and `fuzzy-check` (run `python3 exercises/run.py --all`).
- `exercises/container.py`, standard library only, with a `Run me when:` line. Commands:
  - `build [--target exercises|book]`: build the image. The tag comes from a hash of the build inputs (`docker/` and the requirements files), so that two worktrees with the same inputs share one image and a build that is already there is not done again.
  - `exec [--target T] [--network] [--out DIR] -- CMD...`: build if necessary, then run `CMD` in a new container. The current checkout is mounted read-only over `/opt/fuzzy`, so the container runs the files of this worktree. No network unless `--network` is given. `--out DIR` mounts a host folder writable at `/out`. The exit code is the exit code of `CMD`. The container is removed at the end.
  - `shell [--target T]`: an interactive shell for a reader.
  - If Docker is missing or the daemon does not answer, exit with a clear message and a code that is not 0. Never skip.
- `exercises/test_container.py`: the gate. It must prove, with real containers:
  1. Both targets build.
  2. The user in the container is not root. The DuckDB program and the Python package report the pinned versions.
  3. `exec -- python3 exercises/test_load.py` and `exec -- python3 exercises/run.py 05` pass with no network.
  4. A failing inner command gives a failing exit code (use `exec -- python3 -c "raise SystemExit(7)"`).
  5. A file changed in `/work/fuzzy` does not change the checkout, and `fuzzy-reset` restores it (do both in one `exec` with `sh -c`).
  6. The image alone, with no mount, runs `python3 exercises/test_load.py` (the self-contained path of a reader who built the image).
  7. A network call in the container fails when `--network` is not given.
- `docker/README.md`: the reader instructions. Build, start a shell, run one query with the DuckDB program, open the notebooks with Jupyter from the container (publish the port to `127.0.0.1` only), change a CSV value, restore with `fuzzy-reset`, run all checks with `fuzzy-check`. Give the commands for Linux, macOS and Windows PowerShell where they differ. Write it as `voice.md` says for guides.

## Do not change

- `exercises/run.py`, the notebooks, the cases, `README.md`, `exercises/README.md`. Step `54-reader-docs` links your `docker/README.md` from them.

## Done when

- The gate passes two times in a row, the second time without an image build.

## Record

- Gate: `python3 exercises/test_container.py`
- Date: 2026-12-01
- Result: pass, two times in a row, the second time without an image build. The gate has 20 checks, including three parallel `build` calls of existing images (none rebuilds). A separate manual run of three parallel builds of a missing image: one built, two waited and found the image.
- Pins: base image `python:3.12.16-slim-bookworm` with the digest of the multi-architecture index in `docker/Dockerfile`; `duckdb` program v1.5.6 (official `duckdb_cli-linux-{amd64,arm64}.gz` from the GitHub release v1.5.6, SHA-256 of each file in the Dockerfile); Python package `duckdb==2.0.1`; all other Python packages exact in `docker/requirements.txt` (a full freeze of the image; direct packages: pandas 3.1.2, numpy 2.5.5, ipykernel 7.4.0, nbformat 5.11.1, nbclient 0.11.0 as on the host, jupyterlab 4.6.6, which the host venv does not have). `book` adds Debian pandoc, poppler-utils, DejaVu fonts, and WeasyPrint 70.0 (`docker/requirements-book.txt`).
- Sizes: `exercises` 859 MB, `book` 1.29 GB.
- Users: the container runs with the host user id and group id (`--user`), with `/home/reader` and `/work` open for writing. Files in `--out DIR` belong to the host user. Tested with the host uid (1000), and with uid 12345 and 54321 (read the read-only mount, write the copy, run `test_load.py`). If the host user is root, `container.py` uses the user `reader` of the image. On Windows `container.py` does not pass `--user`.
- `python3 exercises/container.py exec -- python3 exercises/run.py --all`: exit 0, "all 18 passed", 618 `ok` case lines, about 21 s, no network. Same result as the host. No case differs.
- Windows PowerShell variants in `docker/README.md` (`mkdir my-work` and the `docker run ... -v "${PWD}/my-work:/out"` command): not run here, because there is no Windows host. Every other command in `docker/README.md` was run once on Linux. The interactive `docker run -it` commands ran through `script` to give them a terminal.
- Notes: the tag hashes `docker/` and the requirements files only (as the step says), so the copy of the repository baked into a shared image comes from the worktree that built it first. `exec` always uses the mounted files. The options `--port` and `--user` of `container.py` are not in the step text. `--port N` publishes 127.0.0.1 only and implies a network; `--user` is for the test of other user ids.

## Resume notes

(none)
