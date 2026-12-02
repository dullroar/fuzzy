-- Run me when: you review SELECT. Run Course/00-Setup-Scripts.sql first (from the repository root).
-- DuckDB has no USE and no GO. Each statement ends with a semicolon.

-- Simple SELECT.
SELECT *
FROM course.Customer;

-- Order the results.
SELECT *
FROM course.Customer
ORDER BY LastName, FirstName;

-- Only grab the first 3, by ORDER BY. SQL Server says TOP 3. DuckDB says LIMIT 3, at the end.
-- Two customers have the first name Herbert. Add LastName to the ORDER BY, or the
-- third row can change from one run to the next.
SELECT
    *
FROM course.Customer
ORDER BY FirstName, LastName
LIMIT 3;

-- Only specific columns.
-- DuckDB puts NULL last in an ascending sort. SQL Server puts it first. NULLS FIRST keeps the
-- SQL Server order, and Street breaks the ties.
SELECT
    Street,
    City,
    State,
    ZIP
FROM course.Customer
ORDER BY ZIP NULLS FIRST, Street;

-- SELECT DISTINCT.
SELECT DISTINCT
    LastName
FROM course.Customer
ORDER BY LastName;

-- Ordinal ORDER BY, column rename, GROUP BY, COUNT.
-- Very common EDA pattern.
-- Note suffixes in LastName, we will deal with later.
-- A name with a space or a symbol goes in double quotes (SQL Server used square brackets).
SELECT DISTINCT
    LastName,
    COUNT(*) AS "# by Last Name"
FROM course.Customer
GROUP BY LastName
ORDER BY 2 DESC, 1;
