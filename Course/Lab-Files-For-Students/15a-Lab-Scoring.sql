-- Run me when: you do the scoring lab. Run Course/Lab-Files-For-Students/00-Setup-Scripts.sql first
-- (from the repository root). Write your answers below the exercise, and run them in DuckDB.
-- SQL Server wrote ISNULL(a, '') = ISNULL(b, '') to compare two columns that can be NULL. That test treats
-- NULL and an empty text as the same. DuckDB has a test for exactly this: a IS NOT DISTINCT FROM b is true
-- when both are NULL or both have the same value, and it does not treat '' as NULL.

-- Let's say you receive a list from Marketing (it's always Marketing) of a sign-up sheet
-- from some contest, and they want to see who are already customers. We're going to use
-- the exact same data that is already in Customer, so whatever we try and match on will
-- match. The question becomes - can we tune the matching to have LESS attributes and still
-- maintain an accurate match?
-- Consider the following:
SELECT DISTINCT
    LastName,
    FirstName,
    Street,
    City,
    State,
    ZIP,
    Phone
FROM course.Customer
ORDER BY LastName, FirstName, Street, City, State;

-- We won't bother with scoring, since we know we have exact matches. We will just
-- count results.
-- The # of rows in Customer:
SELECT count(*) AS "Total" FROM course.Customer;

-- Let's match!
WITH MarketingList
AS
(
    SELECT DISTINCT
        LastName,
        FirstName,
        Street,
        City,
        State,
        ZIP,
        Phone
    FROM course.Customer
)
SELECT
    M.*
FROM MarketingList M
INNER JOIN course.Customer C ON
    M.LastName IS NOT DISTINCT FROM C.LastName
    AND M.FirstName IS NOT DISTINCT FROM C.FirstName
    AND M.Street IS NOT DISTINCT FROM C.Street
    AND M.City IS NOT DISTINCT FROM C.City
    AND M.State IS NOT DISTINCT FROM C.State
    AND M.ZIP IS NOT DISTINCT FROM C.ZIP
    AND M.Phone IS NOT DISTINCT FROM C.Phone;

-- Perfect! We expect to match 10 and we did, no more, no less.

-- EXERCISE 1:
-- Can you "tune" the match to use less attributes (less typing,
-- less bugs, more speed) and retain the exact same results?
-- Can you be SURE they are the same results? Write a query that proves it: it must find a
-- difference if one exists, even a difference in how many times a row comes back.
-- CHECK: Your tuned match gives 10 rows. Your proof query gives 0 rows (no difference) on this data.
-- If you add a customer who differs from an existing one only in a column that you left out,
-- your proof query must show a difference.
