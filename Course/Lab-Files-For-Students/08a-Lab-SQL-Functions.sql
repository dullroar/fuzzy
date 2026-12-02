-- Run me when: you do the SQL functions lab. Run Course/Lab-Files-For-Students/00-Setup-Scripts.sql first
-- (from the repository root). Write your answer below the exercise, and run it in DuckDB.

-- Given the following string. SQL Server has DECLARE. DuckDB has SET VARIABLE and getvariable.
SET VARIABLE FullName = 'John Smith Jr';
SELECT getvariable('FullName') AS "Full Name";

-- EXERCISE 1:
-- Parse the above into LastName, FirstName and Suffix columns and display those instead.
-- DO NOT USE HARDCODED OFFSETS - you have to "look up" where the word breaks are with function(s)
-- There are many tools in your toolbox and multiple solutions. Tools CAN include:
-- left(FullName, len)
-- right(FullName, len)
-- substring(FullName, startpos, len)
-- instr(FullName, ' ')   -- the position of the first space; SQL Server called it CHARINDEX
-- regexp_matches(FullName, ' ')   -- a pattern test; SQL Server called it PATINDEX
-- reverse(FullName) -- Think about it
-- CTEs
-- Can you make it work WITHOUT CTEs *and* substring?
-- CHECK: one row with the columns LastName, FirstName and Suffix: Smith, John and Jr.
-- Then change the string in SET VARIABLE to 'Mary Jones Sr' and check that your query still works.
