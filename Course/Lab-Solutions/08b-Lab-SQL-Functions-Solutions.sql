-- Run me when: you want to check your answers to the SQL functions lab. Run
-- Course/00-Setup-Scripts.sql first (from the repository root).

-- Given the following string. SQL Server has DECLARE. DuckDB has SET VARIABLE and getvariable.
SET VARIABLE FullName = 'John Smith Jr';
SELECT getvariable('FullName') AS "Full Name";

-- EXERCISE 1:
-- Parse the above into LastName, FirstName and Suffix columns and display those instead.
-- DO NOT USE HARDCODED OFFSETS - you have to "look up" where the word breaks are with function(s)
-- Can you make it work WITHOUT CTEs *and* substring?

-- SOLUTION 1: Lots o' functions!
SELECT
    substring(FullName,
              instr(FullName, ' ') + 1,
              length(FullName) -
                  instr(FullName, ' ') -
                  instr(reverse(FullName), ' '))                       AS "LastName",
    left(FullName, instr(FullName, ' ') - 1)                           AS "FirstName",
    right(FullName, instr(reverse(FullName), ' ') - 1)                 AS "Suffix"
FROM (SELECT getvariable('FullName') AS FullName) AS Input;

-- SOLUTION 2: CTEs working left-to-right. Slower but easier to comprehend?
WITH ExtractFirstName
AS
(
    SELECT
        left(FullName, instr(FullName, ' ') - 1)                       AS "FirstName",
        right(FullName, length(FullName) - instr(FullName, ' '))       AS "Remainder"
    FROM (SELECT getvariable('FullName') AS FullName) AS Input
)
SELECT
    left(Remainder, instr(Remainder, ' ') - 1)                         AS "LastName",
    FirstName,
    right(Remainder, length(Remainder) - instr(Remainder, ' '))        AS "Suffix"
FROM ExtractFirstName;

-- SOLUTION 3: No CTEs or substring. My eyes! (claw, claw)
-- Anyway, you get the gist, many ways to solve a problem, etc.
-- trim removes the spaces that are left over when the first name and the suffix are replaced.
SELECT
    trim(replace(replace(getvariable('FullName'), FirstName, ''), Suffix, '')) AS "LastName",
    FirstName,
    Suffix
FROM
(
    SELECT
        left(getvariable('FullName'), instr(getvariable('FullName'), ' ') - 1)             AS "FirstName",
        right(getvariable('FullName'), instr(reverse(getvariable('FullName')), ' ') - 1)   AS "Suffix"
) AS FirstNameAndSuffix;

-- SOLUTION 4: DuckDB can split text at a delimiter, so no offsets are needed at all.
SELECT
    split_part(getvariable('FullName'), ' ', 2) AS "LastName",
    split_part(getvariable('FullName'), ' ', 1) AS "FirstName",
    split_part(getvariable('FullName'), ' ', 3) AS "Suffix";
