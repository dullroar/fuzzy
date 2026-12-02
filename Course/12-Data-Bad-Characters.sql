-- Run me when: you do the bad characters lesson. Run Course/00-Setup-Scripts.sql first
-- (from the repository root). Then run this file in DuckDB.
-- SQL Server has variables (DECLARE @x). Here a one-row CTE holds the value.
-- DuckDB has no LEN that ignores trailing spaces: length() counts every character.
-- DuckDB collations are fewer than SQL Server's: NOCASE (ignore case), NOACCENT (ignore accents)
-- and NOCASE.NOACCENT (both). Text with no collation compares as binary text.

-- TRIM
WITH Input
AS
(
    SELECT '    Value    ' AS "PaddedWithSpaces"
)
SELECT
    PaddedWithSpaces                           AS "Original value",
    length(PaddedWithSpaces)                   AS "Original length",
    ltrim(rtrim(PaddedWithSpaces))             AS "Trimmed - old way",
    trim(PaddedWithSpaces)                     AS "Trimmed - new way",
    length(trim(PaddedWithSpaces))             AS "Trimmed length"
FROM Input;

-- "Invisible whitespace" - e.g., tabs
-- trim() removes only spaces unless you name the characters. chr(9) is the tab.
WITH Input
AS
(
    SELECT chr(9) || chr(9) || 'Value' || chr(9) || chr(9) AS "PaddedWithTabs"
)
SELECT
    PaddedWithTabs                                 AS "Original value",
    length(PaddedWithTabs)                         AS "Original length",
    ltrim(rtrim(PaddedWithTabs))                   AS "Trimmed - old way",
    trim(PaddedWithTabs)                           AS "Trimmed - new way",
    length(trim(PaddedWithTabs))                   AS "Trimmed length",
    trim(PaddedWithTabs, ' ' || chr(9))            AS "Corrected TRIM",
    length(trim(PaddedWithTabs, ' ' || chr(9)))    AS "Corrected trimmed length"
FROM Input;

-- COLLATE and you!
-- The first column ignores case. The second column ignores accents.
CREATE OR REPLACE TABLE course.FakeTable
(
    LastName1 VARCHAR COLLATE NOCASE,
    LastName2 VARCHAR COLLATE NOACCENT
);

INSERT INTO course.FakeTable (LastName1, LastName2) VALUES ('Lehmer', 'LEHMER');

-- This causes an error: DuckDB cannot combine two different collations.
SELECT
    LastName1,
    LastName2,
    CASE WHEN LastName1 = LastName2 THEN 'Equal' ELSE 'Not equal' END AS "Compare names"
FROM course.FakeTable;

-- COLLATE and you! Pick one side...
-- Both sides now ignore accents only, and the case still counts: 'Lehmer' is not 'LEHMER'.
-- The collation you pick decides the answer, not only the error.
SELECT
    LastName1,
    LastName2,
    CASE WHEN LastName1 COLLATE NOACCENT = LastName2 THEN 'Equal' ELSE 'Not equal' END AS "Compare my name"
FROM course.FakeTable;

-- or the other... Both sides now ignore case, so the names are equal.
SELECT
    LastName1,
    LastName2,
    CASE WHEN LastName1 = LastName2 COLLATE NOCASE THEN 'Equal' ELSE 'Not equal' END AS "Compare my name"
FROM course.FakeTable;

-- or both (in this case overriding both to a third collation). Note this collation
-- ignores case and accents! The SQL Server lesson used a case-sensitive third collation, and
-- got 'Not equal'. To get that answer here, use COLLATE "binary" on both sides.
SELECT
    LastName1,
    LastName2,
    CASE
        WHEN LastName1 COLLATE NOCASE.NOACCENT = LastName2 COLLATE NOCASE.NOACCENT THEN 'Equal'
        ELSE 'Not equal'
    END AS "Compare my name"
FROM course.FakeTable;
