-- Run me when: you want to check your answers to the SELECT and CTEs lab. Run
-- Course/00-Setup-Scripts.sql first (from the repository root).

-- It is often easier to comprehend or work on things by chopping them up, especially
-- during EDA or fuzzy matching. A series of "ETL" steps into successive tables
-- with CREATE TABLE ... AS SELECT is great, but sometimes you don't have write access to
-- any database. So we can use CTEs to emulate those steps.
-- Given the Customer table:
SELECT * FROM course.Customer ORDER BY LastName, FirstName, Street, City, State;

-- Consider the following statistics - we will cover the functions in a bit, but you know what they do.
SELECT
    State,
    SUM(TotalPurchases) AS "Inventory Transactions",
    SUM(TotalSpent)     AS "Sales Revenue",
    COUNT(*)            AS "# Customers in State"
FROM course.Customer
GROUP BY State
ORDER BY State;

-- Can you replicate that as a series of steps?
-- EXERCISE 1: StateSalesTransactions has State, TotalPurchases and TotalSpent for every row.
-- EXERCISE 2: StateSalesStatistics has the statistics, for paying customers only.
-- EXERCISE 3: The top three states by sales revenue, highest first.

-- SOLUTION 1: All ten rows. The paying-customer filter belongs to exercise 2, so it is not here.
WITH StateSalesTransactions
AS
(
    SELECT
        State,
        TotalPurchases,
        TotalSpent
    FROM course.Customer
)
SELECT * FROM StateSalesTransactions ORDER BY State, TotalSpent;

-- SOLUTION 2: A paying customer has neither a NULL nor a 0 in TotalPurchases or TotalSpent.
-- COALESCE turns a NULL into 0, so the same test removes both.
WITH StateSalesTransactions
AS
(
    SELECT
        State,
        TotalPurchases,
        TotalSpent
    FROM course.Customer
),
StateSalesStatistics
AS
(
    SELECT
        State,
        SUM(TotalPurchases) AS "Inventory Transactions",
        SUM(TotalSpent)     AS "Sales Revenue",
        COUNT(*)            AS "PAYING Customers in Each State"
    FROM StateSalesTransactions
    WHERE
        0 <> COALESCE(TotalPurchases, 0)
        AND 0.0 <> COALESCE(TotalSpent, 0.0)
    GROUP BY State
)
SELECT * FROM StateSalesStatistics ORDER BY State;

-- SOLUTION 3: LIMIT 3 replaces TOP 3.
WITH StateSalesTransactions
AS
(
    SELECT
        State,
        TotalPurchases,
        TotalSpent
    FROM course.Customer
),
StateSalesStatistics
AS
(
    SELECT
        State,
        SUM(TotalPurchases) AS "Inventory Transactions",
        SUM(TotalSpent)     AS "Sales Revenue",
        COUNT(*)            AS "PAYING Customers in Each State"
    FROM StateSalesTransactions
    WHERE
        0 <> COALESCE(TotalPurchases, 0)
        AND 0.0 <> COALESCE(TotalSpent, 0.0)
    GROUP BY State
)
SELECT * FROM StateSalesStatistics ORDER BY "Sales Revenue" DESC LIMIT 3;
