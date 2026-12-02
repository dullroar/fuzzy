-- Run me when: you want to check your answer to the JSON lab. Run Course/00-Setup-Scripts.sql first
-- (from the repository root).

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
-- Original defect fixed: the exercise asked for two columns, but its solution gave three.

-- SOLUTION 1:
SELECT
    json_extract_string(ImportLine, '$.customer.lastName')   AS "LastName",
    json_extract_string(ImportLine, '$.customer.firstName')  AS "FirstName",
    json_extract_string(ImportLine, '$.customer.middleName') AS "MiddleName"
FROM course.JSONDemo;
