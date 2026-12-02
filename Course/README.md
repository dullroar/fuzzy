# Course files

The course scripts and labs run in DuckDB. They read the CSV files in `data/`. You need no database server.

1. Set up DuckDB with [exercises/README.md](../exercises/README.md).
2. From the repository root, start `duckdb` and run the setup script. It loads the course tables:

   ```text
   .read Course/00-Setup-Scripts.sql
   ```

3. Open the lesson scripts (`01-...` to `17c-...`) in order. Run one in the same `duckdb` session (the tables live in memory), for example
   `.read Course/01-Review-SELECT.sql`. A file name with a space needs quotes:
   `.read "Course/Lab-Files-For-Students/17d-Lab-Generating SQL.sql"`.

## Labs

| Folder | Content |
| --- | --- |
| `Lab-Files-For-Students/` | Setup script and the lab files (`NNa-Lab-...`) |
| `Lab-Solutions/` | The paired solutions (`NNb-Lab-...-Solutions`) |
| `Lab-Files-For-Students.zip` | The student folder in one archive |

Give students the zip file. Do not give them `Lab-Solutions/`. The zip file is self-contained. It holds the
lab files, the CSV files in `data/` (with `data/capstone/incoming.csv`), `sql/setup/` and a `README.md` that
tells the student how to unzip it, start DuckDB and run the first lab. The paths in the zip keep the layout of
the repository, so the relative paths in the labs work when the unzipped folder is the working directory. A
student needs only DuckDB, not this repository. The zip never holds a solution, `data/capstone/truth.csv`, an
answer file or a case file.

The zip file, the container and the curriculum are three views of one course:

- The container (`exercises/container.py`) is the reference environment. It has the whole repository.
- The curriculum is the book (the notebooks) and the lesson scripts. The labs are its exercises.
- The zip file is the student part of the curriculum, made to run alone. `exercises/test_bundle.py` unzips it
  and runs each lab in a container that sees only the unzipped folder.

Run `python3 exercises/check_book.py` to check that the zip file is a fresh rebuild, holds each student lab and
holds none of the forbidden files. To make the zip file again, run
`python3 exercises/check_book.py --rebuild-zip`. To prove that it runs alone, run
`python3 exercises/test_bundle.py`.
