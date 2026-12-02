-- Run me when: you do the data quality lesson. Run Course/00-Setup-Scripts.sql first
-- (from the repository root). Then run this file in DuckDB.
-- DuckDB has no ISNULL or LEN: use coalesce and length. upper() makes the suffix test
-- ('JR' matches 'Jr') give the result you expect.

-- What do we have?
SELECT * FROM course.Customer ORDER BY LastName, FirstName, City, State, ZIP;

-- "Exceptions" report. Note stacked CTEs as "ETLs" to stepwise refine the data.
-- ETL Step 1 - "Normalize" punctuation, NULLs, etc.
WITH NormalizeCustomer
AS
(
    SELECT
        replace(translate(LastName, '''-.,', '    '), ' ', '')      AS "LastName",
        left(FirstName, 1)                                          AS "FirstInitial",
        left(replace(translate(Street, '.,-', '   '), ' ', ''), 10) AS "Street",
        replace(translate(City, '''-.,', '    '), ' ', '')          AS "City",
        coalesce(State, '')                                         AS "State",     -- Users hate NULLs
        coalesce(ZIP, '')                                           AS "ZIP",
        CASE
            WHEN Phone IS NULL THEN ''
            WHEN length(Phone) < 10 THEN ''
            ELSE left(replace(translate(Phone, '()-', '   '), ' ', ''), 10)
        END                                                         AS "Phone",
        coalesce(TotalPurchases, 0)                                 AS "TotalPurchases",
        coalesce(TotalSpent, 0.0)                                   AS "TotalSpent" -- Just a different way
    FROM course.Customer
),
-- ETL Step 2 - Enhance the data by pulling out elements for separate consideration.
EnhanceCustomer
AS
(
    SELECT
        CASE
            WHEN upper(right(LastName, 2)) IN ('II', 'JR', 'SR')
                THEN left(LastName, length(LastName) - 2)
            WHEN upper(right(LastName, 3)) IN ('III')
                THEN left(LastName, length(LastName) - 3)
            ELSE LastName
        END                                               AS "LastName",
        CASE
            WHEN upper(right(LastName, 2)) IN ('II', 'JR', 'SR')
                THEN right(LastName, 2)
            WHEN upper(right(LastName, 3)) IN ('III')
                THEN right(LastName, 3)
            ELSE ''
        END                                               AS "Suffix",
        FirstInitial,
        Street,
        City,
        State,
        ZIP,
        left(Phone, 3)                                    AS "Area Code",
        Phone,
        TotalPurchases,
        TotalSpent
    FROM NormalizeCustomer
)
-- ETL Step 3 - Work with the cleaned data.
SELECT * FROM EnhanceCustomer
ORDER BY LastName, Suffix, FirstInitial, City, State, ZIP;
