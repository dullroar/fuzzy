-- Run me when: you do the JSON lab. Run Course/Lab-Files-For-Students/00-Setup-Scripts.sql first (from the repository root).
-- Write your answer below the exercise, and run it in DuckDB.

-- We've seen that SQL can parse and query XML text. Let's play with JSON. Neither SQL Server
-- nor DuckDB needs a special column for it: you store it as a string, like this:
SELECT
    ImportLine
FROM course.JSONDemo;

-- You can extract a value from the JSON with the json_extract_string function and a
-- "JQuery-like" ("Jquery-lite") path. SQL Server called it JSON_VALUE. For example:
-- json_extract_string(ImportLine, '$.customer.lastName')
-- A path that is not in the JSON gives NULL, not an error.

-- EXERCISE 1:
-- 1. Extract out three columns from course.JSONDemo - LastName, FirstName and MiddleName.
-- CHECK: one row with the columns LastName, FirstName and MiddleName. The first two have
-- text. The third is NULL, because the JSON has no middle name.
-- Then change the lastName in the JSON of Course/Lab-Files-For-Students/00-Setup-Scripts.sql, run that file again,
-- and check that your query shows the new name.
