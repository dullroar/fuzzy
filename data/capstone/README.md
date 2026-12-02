# Capstone data

Two files for the capstone lab (`Course/Lab-Files-For-Students/18a-Lab-Capstone.sql`). All values are synthetic:
rows are copied from `data/customers.csv` or invented (`example.com` and `.test` addresses, `555` phone numbers).
No file here describes a real person. The files are UTF-8 with LF line ends. An empty field is NULL (see `data/README.md`).

## `incoming.csv`

A list of 41 people from a partner. It has the columns of `data/incoming_customers.csv`:
`incoming_id`, `first_name`, `last_name`, `company_name`, `address`, `city`, `county`, `state`, `zip`, `country`,
`phone1`, `phone2`, `email`, `web_address`. `incoming_id` is 1 to 41 and links to nothing in the master.

How it was made (`exercises/course/capstone/build_data.py` writes both files, with a fixed order):

- 29 rows are true matches. Each is a row of `data/customers.csv` with dirt that the earlier chapters teach: a nickname,
  swapped first and last names, a period, a comma or capitals in a name, a long street word (`Street`, `North`),
  a ZIP+4, a phone in another format, an email in other case or with spaces, a zero-width space or a no-break space,
  an accent in a city, and a phone that is only in the second phone column.
- 8 rows match nobody. They are invented. Some share a last name, a street name or a city with a customer.
- 4 rows look like a customer but are another person: a household member with the same address and phone, and a
  child with the name of the parent.

## `truth.csv`

The answer key. It is in the repository, and it is not in `Lab-Files-For-Students.zip`. Do not read it before you finish the lab. The columns:

| Column | Meaning |
| --- | --- |
| `incoming_id` | The row of `incoming.csv`. |
| `customer_id` | The `id` in `crm.Customer`. Empty (NULL) when the row is not a true match. |
| `kind` | `match`, `none` (matches nobody) or `trap` (looks like a customer, is another person). |
| `why` | One short phrase: the dirt of a match, or the reason that a `none` or `trap` row is not a match. |

The lab file never reads `truth.csv`. Only the checks of the course section (`python3 exercises/run.py --course capstone`)
read it, to count what the reference solution found, missed and got wrong.

## Check your own result (repository only)

`python3 exercises/run.py --course capstone` checks the reference solution, not your work. To score your work, finish the
lab first. Save the matches of your Exercise 2 in a table, then run this in `duckdb` from the repository root (after the
setup files). It reads `truth.csv`, so it works only where that file is:

```sql
CREATE OR REPLACE TABLE course.CapstoneMine AS
SELECT incoming_id, customer_id, score FROM ...;  -- your Exercise 2 query goes here

WITH Truth AS (
    SELECT * FROM read_csv('data/capstone/truth.csv', header = true,
        columns = {'incoming_id': 'INTEGER', 'customer_id': 'INTEGER', 'kind': 'VARCHAR', 'why': 'VARCHAR'})
),
Joined AS (
    SELECT M.incoming_id, M.customer_id AS mine, T.customer_id AS truth, T.kind
    FROM course.CapstoneMine M INNER JOIN Truth T ON T.incoming_id = M.incoming_id
)
SELECT
    count(*) FILTER (WHERE kind = 'match' AND mine = truth) AS found,
    (SELECT count(*) FROM Truth WHERE kind = 'match') - count(*) FILTER (WHERE kind = 'match' AND mine = truth) AS missed,
    count(*) FILTER (WHERE kind <> 'match' OR mine <> truth) AS false_rows,
    count(*) FILTER (WHERE kind = 'none') AS none_reported,
    count(*) FILTER (WHERE kind = 'trap') AS trap_reported
FROM Joined;
```

The reference solution gives found 29, missed 0 and false_rows 0. The student archive has no `truth.csv`, so it cannot run
this check.
