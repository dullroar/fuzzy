# Fuzzy Data Matching with SQL: student lab files

This folder is all you need for the labs. You need no repository and no database server. You need only
the `duckdb` command line program (https://duckdb.org/docs/installation).

## Unzip and start

1. Unzip `Lab-Files-For-Students.zip`. It makes a folder with these parts:

   | Path | Content |
   | --- | --- |
   | `Course/Lab-Files-For-Students/` | The lab files (`NNa-Lab-...`) and the setup script |
   | `data/` | The CSV files that the labs read |
   | `sql/setup/` | The SQL that loads the tables |

2. Open a terminal in the unzipped folder. This is important: the labs read `data/` and `sql/setup/`
   by relative path, so the unzipped folder must be the working directory.
3. Start DuckDB:

   ```text
   duckdb
   ```

## Run the first lab

1. In `duckdb`, load the course tables. They live in memory, so run this again in each new session:

   ```text
   .read Course/Lab-Files-For-Students/00-Setup-Scripts.sql
   ```

2. Open `Course/Lab-Files-For-Students/02a-Lab-SELECT-and-CTEs.sql` in a text editor. Read the exercise.
   Write your answer below it.
3. Run the file in the same `duckdb` session:

   ```text
   .read Course/Lab-Files-For-Students/02a-Lab-SELECT-and-CTEs.sql
   ```

A lab file name with a space needs quotes: `.read "Course/Lab-Files-For-Students/17d-Lab-Generating SQL.sql"`.
The last lab, `18a-Lab-Capstone.sql`, loads `data/capstone/incoming.csv` by itself.
