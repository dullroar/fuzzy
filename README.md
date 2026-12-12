# Fuzzy Data Matching With SQL

This is version 1.0, the first public release.

For the book-source design and constraints, see [docs/design/](docs/design/README.md).

# Start here

Choose one of two paths.

- **The container (reference environment).** One image holds every tool. Every example and exercise runs in
  it with no network. See [docker/README.md](docker/README.md). Build and start it from the repository root:

  ```sh
  docker build -f docker/Dockerfile --target exercises -t fuzzy:exercises .
  docker run --rm -it --network none fuzzy:exercises
  ```

- **The native setup.** Install Python and DuckDB on your own machine. See
  [exercises/README.md](exercises/README.md).

Then use these documents with the book:

- [Study guides](study-guides/README.md): one guide for each chapter, 01 to 14.
- [Curriculum](docs/curriculum.md): a week-by-week self-study course that ends in a capstone lab.
- [Course labs](Course/README.md): the hands-on labs.

The book, the study guides and the curriculum are also built as PDF and EPUB files in the repository root:

- `fuzzy-data-matching-with-sql.pdf` and `fuzzy-data-matching-with-sql.epub`
- `fuzzy-data-matching-with-sql-study-guides.pdf` and `fuzzy-data-matching-with-sql-study-guides.epub`
- `curriculum.pdf` and `curriculum.epub`

# Introduction

This book contains patterns, practices, techniques and tricks I've picked up over the decades, usually around the problem of "Is ***this*** list of data related to anything in ***that*** table?" The canonical example is a cold call list pulled from..."somewhere" (we'll be kind), and now Marketing (it's always Marketing) wants you to match this list they probably paid for against the company's existing customer database. Why? Lots of reasons, but the chief two are:

This book contains the source code for the Jupyter Book used to build the O'Reilly book of the same name.

# Quick start: CSV files and DuckDB

You need no database server. The examples read the CSV files in [data/](data/README.md) with DuckDB.

1. Follow [exercises/README.md](exercises/README.md) to install the software and run your first query.
2. Install `exercises/env/requirements-notebook.txt` and start `jupyter lab` in the repository root. Open the
   numbered notebooks (`00-Preface.ipynb` to `14-Data-Model.ipynb`) in the order of `_toc.yml`.
   Dates (chapter 07) comes before Email (chapter 05).
3. Do the labs in [Course/](Course/README.md). Download the student files from
   [Course/Lab-Files-For-Students.zip](Course/Lab-Files-For-Students.zip).
4. Check the whole book with `python3 exercises/check_book.py`. It runs all 15 notebooks from fresh
   kernels, builds the book in a temporary folder and compares the student archive with its source.
   It also needs `jupyter-book` 1.x (`python -m pip install "jupyter-book<2"`).

`requirements.txt` in this folder is a pinned freeze of the original authoring environment (2023, older Python). You do
not need it for the exercises or the labs. Use `exercises/env/requirements-notebook.txt` instead.

The old SQL Server and Postgres setup is archival. See [Setup/README.md](Setup/README.md).

# Acknowledgments

Ken Astl built the original Docker environments for the book in February 2023: the SQL Server and PostgreSQL containers with Jupyter, the scripts that load the data when a container starts, and the pinned package versions. That work is kept in `Setup/Docker/` as the archival setup of the original SQL Server edition, and it is the ancestor of the container in `docker/`.

Some ideas here were taken from [Ponytail](https://github.com/DietrichGebert/ponytail) with great gratitude.

# License

This repository is released under the MIT License. See [LICENSE](LICENSE).
