# Run the book in a container

You need Docker (on Windows and macOS, Docker Desktop, started and running) and a copy of this repository: clone it with Git, or download it as a ZIP file and unzip it. Nothing else. Open a terminal in the folder of the copy (the one that holds `README.md` and `docker`). The container holds the same tools that
the author's examples were checked with: the same DuckDB, the same Python, the same notebook software.
So when the book shows a result, you get that result, whatever your own machine has installed.

Everything below runs from the repository root (the folder that holds `README.md` and `docker`).
The commands are the same in Linux, macOS and Windows PowerShell. Where they differ, the text says so.

## Build the image

```sh
docker build -f docker/Dockerfile --target exercises -t fuzzy:exercises .
```

The first build downloads about 860 MB and takes a few minutes. After that, Docker reuses what it
already has. The `exercises` image is all you need to read the book and do the labs. (There is a second
target, `book`, with the tools that make the PDF and EPUB files. You do not need it to study.)

## Start a shell

```sh
docker run --rm -it --network none fuzzy:exercises
```

You are now the user `reader`, in a folder named `/work/fuzzy`. It holds a copy of the repository. The
container has no network, on purpose: every example works without one. The container is new each time,
and `--rm` throws it away when you leave with `exit`. That means you cannot break anything for next time.

## Run one query

In the shell, start the DuckDB program, load the data, and ask for the three biggest states:

```sh
duckdb -c ".read sql/setup/01-tables.sql" -c ".read sql/setup/02-views.sql" -c "SELECT State, Total FROM crm.CustomerCountByState ORDER BY Total DESC LIMIT 3"
```

You should see `CA` with 72, `NJ` with 52 and `NY` with 46. (If `duckdb` waits five seconds and prints "Timeout trying to read terminal background color", your terminal does not answer its color question. The result still comes. Start the program as `duckdb -dark-mode` or `duckdb -light-mode` to skip the wait.) For a longer session, type `duckdb` alone, then
type the two `.read` lines and your own queries at the prompt. The database lives in memory, so it is
gone when you close the program.

## Change a CSV value

Customer 15, Thaddeus Ankeny, lives in California. Move him to New Jersey (this edits your copy, and only your copy):

```sh
sed -i '/^15,/ s/,CA,/,NJ,/' data/customers.csv
```

Run the same query again, with `NJ` and `CA` this time:

```sh
duckdb -c ".read sql/setup/01-tables.sql" -c ".read sql/setup/02-views.sql" -c "SELECT State, Total FROM crm.CustomerCountByState WHERE State IN ('CA', 'NJ') ORDER BY State"
```

California drops to 71 and New Jersey rises to 53. Before you run it, did you expect that? Now put
everything back:

```sh
fuzzy-reset
```

`fuzzy-reset` makes `/work/fuzzy` equal to the repository again. Run the query once more to see 72 and 52.

## Run all the checks

```sh
fuzzy-check
```

This runs every lesson case and every notebook, from a fresh kernel each time. It takes about a minute,
and it ends with `all 33 passed`. If you changed a CSV first, some cases can fail. That is the point: the
failure shows you which result moved. Run `fuzzy-reset` and they pass again.

## Open the notebooks with Jupyter

Leave the shell, then start Jupyter in a new container. This time the container needs a network, because
your browser has to reach it. The `127.0.0.1:` part keeps the door open only for your own computer, and
not for the rest of your network:

```sh
docker run --rm -it -p 127.0.0.1:8888:8888 fuzzy:exercises jupyter lab --ip 0.0.0.0 --no-browser
```

Jupyter prints a few lines. Copy the address that starts with `http://127.0.0.1:8888/lab?token=` into
your browser, and open `03-Names-Names-Names.ipynb`. Run the cells from the top. Stop Jupyter with
`Ctrl+C` in the terminal. Anything you changed in the notebooks goes away with the container, so
download a notebook first if you want to keep your edits.

## Keep your work

The container forgets everything when it stops. To keep files, share a folder from your computer.
Linux and macOS:

```sh
mkdir -p my-work
docker run --rm -it --network none --user "$(id -u):$(id -g)" -v "$PWD/my-work:/out" fuzzy:exercises
```

Windows PowerShell:

```powershell
mkdir my-work
docker run --rm -it --network none -v "${PWD}/my-work:/out" fuzzy:exercises
```

Inside the container, whatever you copy into `/out` is in `my-work` on your computer. On Linux the
`--user` option makes those files yours, so you can read and delete them without trouble.

## For people who work on the book

If you have Python 3 on your computer, `python3 exercises/container.py` does the same things with less
typing, and it mounts your checkout read-only, so the container runs the files you have right now:

```sh
python3 exercises/container.py exec -- python3 exercises/run.py 03
python3 exercises/container.py shell
```

It builds the image when it needs one. On Windows, type `py` where the examples show `python3`.
