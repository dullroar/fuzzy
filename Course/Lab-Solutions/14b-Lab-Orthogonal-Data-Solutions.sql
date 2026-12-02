-- Run me when: you want to check your answer to the orthogonal data lab. Run
-- Course/00-Setup-Scripts.sql first (from the repository root).
-- SQL Server has ISDATE and ISNUMERIC. In DuckDB use these tests. Each gives NULL, not an error,
-- when the text does not fit:
--     try_cast(x AS DOUBLE) IS NOT NULL                  is x a number?
--     try_strptime(x, '%m/%d/%Y') IS NOT NULL            is x a date in the form 4/1/2023?
--     try_strptime(x, '%m-%Y') IS NOT NULL               is x a date in the form 4-2023?
-- DuckDB has strpos(text, part) for CHARINDEX. Compare text with the case it has: use upper().
-- A text of 'E' in a number (294.50E02) is scientific notation.

-- This is such a common problem in business. Somewhere in your legacy systems you have
-- fields being used like this, whether you know it or not! They may not be called
-- "user-defined fields" - they may be called "custom fields" or some such. But they're
-- there...
-- Consider the following:
-- (There is no table variable in DuckDB: this is a normal table in the schema course.)
CREATE OR REPLACE TABLE course.UDF AS
SELECT UserDefinedField -- Nice and open.
FROM (VALUES
    (CAST(NULL AS VARCHAR)),
    (''),
    ('Y'),
    ('N'),
    ('Yes'),
    ('No'),
    ('T'),
    ('F'),
    ('True'),
    ('False'),
    ('4/1/2023'),
    ('4-2023'),
    ('1'),
    ('20'),
    ('100'),
    ('2023'),
    ('NY'),
    ('CO'),
    ('WY'),
    ('WA'),
    ('CA'),
    ('IL'),
    ('5021 3401 1 B'),
    ('3401 3401 4 C'),
    ('1034.14'),
    ('294.50E02'),
    ('Traditonal'),
    ('Scored'),
    ('Fast Track')
) AS t(UserDefinedField);

SELECT * FROM course.UDF ORDER BY UserDefinedField NULLS FIRST;

-- Imagine this is just a column in thousands or millions of rows, and they all look like that -
-- that is, all over the place.
-- How to help "The Business" analyze all that? On simple fields with just one type or a few
-- types of values in it, some simple GROUP BY stats may be enough. For something like this?
-- EXERCISE 1:
-- 1. Classify the above data by adding a new column called Classification that contains:
--    a. "Boolean" if the column contains "Y", "N", "T", "F", "Yes", "No", "True", "False",
--    b. "Numeric" if the column contains something that passes the number test above.
--       (Optional - wanna get fancy and see if it has a period in it and then maybe try and
--       classify that differently?)
--    c. "Datetime" if the column passes one of the date tests above.
--    d. "Code?" - if length is < 3 (or 4, or whatever) and has failed all the above tests.
--    e. "Unknown" - whatever's left. Some may be candidates for new pick list(s).
-- CHECK: 29 rows, with the columns UserDefinedField and Classification. Every row has a Classification,
-- and the classifications include Boolean, Numeric, Datetime, Code? and Unknown.
-- EXERCISE 2:
-- 1. Provide summary high-level stats for the above classifications.
-- CHECK: One row for each classification, with the columns Classification and Total. The
-- Total column adds up to 29.

-- SOLUTION 1:
SELECT
    UserDefinedField,
    CASE
        -- Straightforward.
        WHEN UserDefinedField IN ('Y', 'N', 'Yes', 'No', 'T', 'F', 'True', 'False')
            THEN 'Boolean'
        -- When numeric but no period and between 1901 and 2099, guess it's a year.
        WHEN try_cast(UserDefinedField AS DOUBLE) IS NOT NULL
            AND strpos(UserDefinedField, '.') = 0
            AND try_cast(UserDefinedField AS INTEGER) BETWEEN 1901 AND 2099
            THEN 'Year?'
        -- When numeric and no period or "E", presume it is an integer.
        WHEN try_cast(UserDefinedField AS DOUBLE) IS NOT NULL
            AND strpos(UserDefinedField, '.') = 0
            AND strpos(upper(UserDefinedField), 'E') = 0
            THEN 'Integer'
        -- When numeric and contains an "E", presume it is sci notation.
        WHEN try_cast(UserDefinedField AS DOUBLE) IS NOT NULL
            AND strpos(upper(UserDefinedField), 'E') > 0
            THEN 'Scientific Notation'
        -- When numeric and contains a period, presume it's a decimal.
        WHEN try_cast(UserDefinedField AS DOUBLE) IS NOT NULL
            AND strpos(UserDefinedField, '.') > 0
            THEN 'Decimal'
        -- Straightforward. Name each date form that you accept.
        WHEN try_strptime(UserDefinedField, '%m/%d/%Y') IS NOT NULL
            OR try_strptime(UserDefinedField, '%m-%Y') IS NOT NULL
            THEN 'Datetime'
        -- String with a length of three or less is often a legacy mainframe
        -- "code" standing for something else, e.g., "A" - Excellent. These
        -- are good candidates for drop down lists in the new system (if they
        -- live).
        WHEN length(UserDefinedField) BETWEEN 1 AND 3
            THEN 'Code?'
        -- Straightforward.
        WHEN coalesce(UserDefinedField, '') = ''
            THEN 'Empty'
        -- Dunno what it is (yet), More patterns may display themselves in these
        -- allowing more tests to be added above. Things to be on the lookout
        -- for is things that look like they could be split out to a new field
        -- and constrained for DQ, like in a drop down or at least validly typed
        -- (AND NAMED!) fields. Drop down candidates are often in here, like
        -- "Traditional", "Scored" and "Fast Track" in our example data.
        ELSE 'Unknown'
    END AS "Classification"
FROM course.UDF
ORDER BY Classification DESC, UserDefinedField NULLS FIRST;

-- SOLUTION 2:
WITH ClassifiedUDFs
AS
(
    SELECT
        UserDefinedField,
        CASE
            WHEN UserDefinedField IN ('Y', 'N', 'Yes', 'No', 'T', 'F', 'True', 'False')
                THEN 'Boolean'
            WHEN try_cast(UserDefinedField AS DOUBLE) IS NOT NULL
                AND strpos(UserDefinedField, '.') = 0
                AND try_cast(UserDefinedField AS INTEGER) BETWEEN 1901 AND 2099
                THEN 'Year?'
            WHEN try_cast(UserDefinedField AS DOUBLE) IS NOT NULL
                AND strpos(UserDefinedField, '.') = 0
                AND strpos(upper(UserDefinedField), 'E') = 0
                THEN 'Integer'
            WHEN try_cast(UserDefinedField AS DOUBLE) IS NOT NULL
                AND strpos(upper(UserDefinedField), 'E') > 0
                THEN 'Scientific Notation'
            WHEN try_cast(UserDefinedField AS DOUBLE) IS NOT NULL
                AND strpos(UserDefinedField, '.') > 0
                THEN 'Decimal'
            WHEN try_strptime(UserDefinedField, '%m/%d/%Y') IS NOT NULL
                OR try_strptime(UserDefinedField, '%m-%Y') IS NOT NULL
                THEN 'Datetime'
            WHEN length(UserDefinedField) BETWEEN 1 AND 3
                THEN 'Code?'
            WHEN coalesce(UserDefinedField, '') = ''
                THEN 'Empty'
            ELSE 'Unknown'
        END AS "Classification"
    FROM course.UDF
)
-- Now you can start having discussions about the data types, user presentation,
-- names and contents (drop down item labels) for all of these categories.
SELECT
    Classification,
    count(*) AS "Total"
FROM ClassifiedUDFs
GROUP BY Classification
ORDER BY 2 DESC, Classification;
