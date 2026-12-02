-- Run me when: you do the CASE and JOIN lab. Run Course/Lab-Files-For-Students/00-Setup-Scripts.sql first
-- (from the repository root). Write your answers below each exercise, and run them in DuckDB.

-- Sometimes we want to call out missing data so it can be corrected before
-- proceeding.
-- Given the Customer table:
SELECT * FROM course.Customer ORDER BY LastName, FirstName, Street, City, State;

-- EXERCISE 1:
-- Write a query ("report" - let's use a CTE called 'Exceptions') that looks for NULLs in all columns
-- except LastName and FirstName, which were the natural key (as if!) of the system we extracted these
-- from. Which may explain the bad data quality in those columns, but I digress...
-- The query should have the following columns:
-- LastName - will need for later joins.
-- FirstName - ditto.
-- The NAME (NOT value - that's NULL, we know that) of the column with the missing value as a string,
-- e.g., 'ZIP'. Label this 'Attribute'.
-- There should be one row for each missing attribute, e.g., Edwina McDunnough should have two rows
-- in the results, one with an Attribute column value of 'TotalPurchases' and one with 'TotalSpent'.
-- HINT: You will probably need to use UNION to get what you need.
-- CHECK: 4 rows. Jim, Edwina (two rows) and Jane each have missing data.

-- EXERCISE 2:
-- Given the above CTE, build a chained CTE, Categories, where you categorize the missing data by
-- creating a new  column, 'Category', which contains either:
-- 'Address' - if any or all of Street, City, State or ZIP are missing.
-- 'Phone' - if Phone is missing.
-- 'Sales' - if TotalPurchases and/or TotalSpent are missing.
-- 'Unknown' - fell off the end of the CASE you should be using here.
-- The result set should thus contain LastName, FirstName, Attribute, Category.
-- CHECK: 4 rows. No row has the category 'Unknown'.

-- EXERCISE 3:
-- From Categories, INNER JOIN back to Customer by adding the Attribute and Category columns to the
-- end. Order by LastName, FirstName, Attribute.
-- CHECK: only the customers with a row in Categories remain, and Edwina is still in two rows.

-- EXERCISE 4:
-- Change the INNER to a LEFT OUTER. What happened to the result set?
-- CHECK: every customer is in the result, and there are more rows than in course.Customer,
-- because of Edwina. Count the rows, and find the customers with NULL in Category.
