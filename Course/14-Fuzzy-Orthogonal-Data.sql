-- Run me when: you do the orthogonal data lesson. Run Course/00-Setup-Scripts.sql first
-- (from the repository root). Then run this file in DuckDB.
-- SQL Server has ISDATE, ISNUMERIC and CHARINDEX. Here the same results come from:
--     ISNUMERIC(x) = 1   ->  try_cast(x AS DOUBLE) IS NOT NULL
--     ISDATE(x) = 1      ->  try_strptime(x, '<format>') IS NOT NULL (you name each date format)
--     CHARINDEX(a, b)    ->  strpos(b, a)  (note the order of the arguments)
-- try_cast and try_strptime give NULL, not an error, when the text does not fit.
-- A variable (DECLARE @x) is a one-row CTE. The text values are all text, as in a legacy column.

-- Common mainframe/legacy system pattern.
-- NOTE YOU CAN HAVE BOTH PROBLEMS IN THE SAME COLUMN!!!
-- Problem 1: Multiple types of data in one user-defined or
-- "syntactically loose" field.
CREATE OR REPLACE TABLE course.MultipleTypes AS
SELECT UserDefinedField
FROM (VALUES
    ('0'),
    ('3'),
    ('0'),
    ('10'),
    ('Y'),
    ('N'),
    ('N'),
    ('Customer'),
    ('Prospect'),
    ('1/1/1997'),
    (CAST(NULL AS VARCHAR))
) AS t(UserDefinedField);

SELECT UserDefinedField AS "Yikes!" FROM course.MultipleTypes ORDER BY UserDefinedField NULLS FIRST;

-- Need to split these out into pick lists and other single-purpose custom
-- fields. How to help analyze? Classify!
SELECT
    CASE
        WHEN UserDefinedField IN ('Y', 'N', 'T', 'F', 'Yes', 'No', 'True', 'False')
            THEN 'Boolean'
        WHEN try_strptime(UserDefinedField, '%m/%d/%Y') IS NOT NULL THEN 'Date/Time'
        WHEN try_cast(UserDefinedField AS DOUBLE) IS NOT NULL THEN 'Numeric'
        WHEN UserDefinedField IS NULL THEN 'Unknown'
        ELSE 'General String/Dropdown?'
    END AS "Classification Type",
    UserDefinedField
FROM course.MultipleTypes
ORDER BY 1, UserDefinedField;

-- Problem 2: Multiple types of data IN THE SAME VALUE. I once saw eight (8) orthoginal values in
-- one field!
-- Originating bank #, servicing bank #, loan origination date, credit classification.
-- Could do all kinds of crazy embedded functions to parse it all apart, or a simple
-- matter of left-to-right ETLs. Think car/cdr in Lisp, but no recursion (we could do
-- that in a user-defined function in SQL).
WITH Input
AS
(
    SELECT '1405 1301 2001 A' AS "UserDefinedField"
),
FirstPart
AS
(
    SELECT
        left(UserDefinedField, strpos(UserDefinedField, ' ') - 1)                      AS "OriginatingBank",
        right(UserDefinedField, length(UserDefinedField) - strpos(UserDefinedField, ' ')) AS "Rest"
    FROM Input
),
SecondPart
AS
(
    SELECT
        OriginatingBank,
        left(Rest, strpos(Rest, ' ') - 1)          AS "ServicingBank",
        right(Rest, length(Rest) - strpos(Rest, ' ')) AS "Rest"
    FROM FirstPart
),
TheRest
AS
(
    SELECT
        OriginatingBank,
        ServicingBank,
        left(Rest, strpos(Rest, ' ') - 1)          AS "LoanOriginationDate",
        right(Rest, length(Rest) - strpos(Rest, ' ')) AS "CreditQuality"
    FROM SecondPart
)
SELECT * FROM TheRest;
