"""Open an in-memory DuckDB database with the teaching tables and views loaded.

Run me when: a notebook or script needs the book's data. Import it from the repository root:

    from exercises.env.load import connect
    con = connect()
    con.sql("SELECT count(*) FROM crm.Customer").show()

The data comes from the CSV files in data/ (or from data_dir). Nothing is stored between sessions.
"""
import os

import duckdb

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SETUP_DIR = os.path.join(REPO, "sql", "setup")


def setup_files():
    """Return the setup SQL files, in the order to run them."""
    return sorted(
        os.path.join(SETUP_DIR, name)
        for name in os.listdir(SETUP_DIR)
        if name.endswith(".sql")
    )


def load(con, data_dir=None):
    """Run the setup SQL on con. Paths in the SQL are relative to the working directory.

    This function changes to the repository root while it loads, then changes back.
    Pass data_dir to read the CSVs from another folder (the folder can have spaces).
    """
    if data_dir is not None:
        data_dir = os.path.abspath(data_dir)
    old = os.getcwd()
    os.chdir(REPO)
    try:
        if data_dir is not None:
            con.execute("SET VARIABLE data_dir = ?", [os.fspath(data_dir)])
        for path in setup_files():
            with open(path, encoding="utf-8") as f:
                con.execute(f.read())
    finally:
        os.chdir(old)
    return con


def connect(database=":memory:", data_dir=None):
    """Return a new connection with the tables and views loaded."""
    return load(duckdb.connect(database), data_dir)
