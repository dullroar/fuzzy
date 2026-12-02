-- Run me when: you do the data quality lab. Run Course/00-Setup-Scripts.sql first
-- (from the repository root). Write your answers below the exercise, and run them in DuckDB.
-- This file keeps its original name (13a) in the Lab-Solutions folder. The lab has no student file
-- and no one right answer: the query below is a starting point, and the CHECK lines tell you
-- whether your own query lost or changed any customer.
-- DuckDB has no ISNULL or LEN: use coalesce and length. upper() makes the suffix test
-- ('JR' matches 'Jr') give the result you expect.

-- There is no right answer to this lab, and will be no solution!
-- You can use this time to catch up and consolidate your learning
-- so far. If you want to be a bit directed, then consider the following
-- series of some normalization and data enhancement:

-- ETL Step 1 - "Normalize" punctuation, NULLs, etc.
WITH NormalizeCustomer
AS
(
    SELECT
        replace(translate(LastName, '''-.,', '    '), ' ', '')      AS "LastName",
        FirstName,
        Street,
        replace(translate(City, '''-.,', '    '), ' ', '')          AS "City",
        coalesce(State, '')                                         AS "State",     -- Users hate NULLs
        coalesce(ZIP, '')                                           AS "ZIP",
        CASE
            WHEN Phone IS NULL THEN ''
            WHEN length(Phone) < 10 THEN ''
            ELSE left(replace(translate(Phone, '()-', '   '), ' ', ''), 10)
        END                                                         AS "Phone"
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
        FirstName,
        Street,
        City,
        State,
        ZIP,
        Phone
    FROM NormalizeCustomer
)
-- ETL Step 3 - Work with the cleaned data.
SELECT * FROM EnhanceCustomer
ORDER BY LastName, Suffix, FirstName, City, State, ZIP;

-- Exercise 1:
-- 1. Using your solutions or the ones provided from prior exercises, enhance the
--    data further by performing some data cleansing.
-- 2. Similarly, taking the cleaned data, split address and phone out into their
--    constituent pieces, almost like they would be if the world was always in
--    third normal form (3NF).
-- 3. Run some EDA on the results - simple stats on various columns with aggregate
--    functions and GROUP BY.
-- Have fun!
-- CHECK: The reference query above gives 10 rows and 8 columns. Your own cleansed query
-- still gives 10 rows, one for each customer, and no State, ZIP or Phone in it is NULL.
