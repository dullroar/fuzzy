-- Run me when: you do the SELECT and CTEs lab. Run Course/Lab-Files-For-Students/00-Setup-Scripts.sql first
-- (from the repository root). Write your answers below each exercise, and run them in DuckDB.
-- DuckDB has no TOP: use LIMIT at the end of the query. Put a name in double quotes if it has a space.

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
-- Why? Because it's good to understand what's going on. Because it's good for you!
-- Because I said so! Eat your vegetables!
--
-- EXERCISE 1:
-- Create a CTE called StateSalesTransactions containing the State, TotalPurchases and TotalSpent
-- columns for every row in course.Customer.
-- CHECK: SELECT * FROM StateSalesTransactions gives 10 rows and 3 columns.

-- EXERCISE 2:
-- Create a chained CTE using StateSalesTransactions called StateSalesStatistics that does
-- the above aggregate functions and gives those column names (or something similar). Note that column
-- aliases can correct bad naming (like here) and make the data more meaningful to "The Business."
-- Also filter out any customers with 0 in TotalPurchases or TotalSpent - we only want PAYING
-- customers. A customer with NULL in these columns did not pay, either.
-- CHECK: SELECT * FROM StateSalesStatistics gives 5 rows (one for each state with a paying customer)
-- and 4 columns. The statistics count only paying customers.

-- EXERCISE 3:
-- Select the top three states from StateSalesStatistics by total sales revenue, order by
-- sales revenue in descending order (highest first).
-- CHECK: 3 rows, and the revenue goes down from one row to the next.
