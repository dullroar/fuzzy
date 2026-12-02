-- Run me when: you want to check your answer to the COLLATE lab. Run
-- Course/00-Setup-Scripts.sql first (from the repository root).
-- DuckDB has no table variable (DECLARE @x TABLE): use a normal table in the schema course.
-- DuckDB collations: NOCASE (ignore case), NOACCENT (ignore accents), NOCASE.NOACCENT (both).
-- A column with no collation compares as binary text. The Latin1_General_* names are SQL Server only.

-- Think about characters. Consider the following:
-- The first column is binary, the second ignores case and accents, the third ignores accents only.
-- The three values are not the same text: they differ in case and in accents.
CREATE OR REPLACE TABLE course.Collations
(
    "Binary"            VARCHAR,
    "CaseInsensitive"   VARCHAR COLLATE NOCASE.NOACCENT,
    "AccentInsensitive" VARCHAR COLLATE NOACCENT
);

INSERT INTO course.Collations VALUES ('¿Hola?', '¿HÓLA?', '¿Hóla?');

SELECT * FROM course.Collations;

-- Note that the second and third columns together yield a "Cannot combine types with different
-- collation" error. The binary column goes with any other column, and the compare then uses
-- the collation of the other column.
-- Remove the comment marks and run this to see the error.
/*
SELECT
    CASE WHEN CaseInsensitive = AccentInsensitive THEN 'Equal!' ELSE 'Not Equal!' END AS "CI to AI"
FROM course.Collations;
*/

-- EXERCISE 1:
-- 1. Create a new table, course.SingleCollation, with three columns:
--    First
--    Second
--    Third
--    Pick a single collation or the default one (don't specify),
-- 2. Populate course.SingleCollation with the values from course.Collations, but with all
--    three columns in the source translated to a single collation (pick one -
--    it can even be a new one) for all the source columns. Do you even have to
--    do anythihg?
-- 3. Re-try the commented out-code above, replacing the column names from
--    course.Collations with those from course.SingleCollation. Compare all three pairs.
-- CHECK: The query of step 3 gives 1 row and 3 columns, and no error. With a collation that ignores
-- case and accents, every pair is Equal. With no collation, you can say which pairs are Equal and why.

-- SOLUTION 1:
-- All three columns get the collation NOCASE.NOACCENT. The INSERT changes the collation of the
-- values to the collation of the target column, so you do not have to do anything more.
CREATE OR REPLACE TABLE course.SingleCollation
(
    "First"  VARCHAR COLLATE NOCASE.NOACCENT,
    "Second" VARCHAR COLLATE NOCASE.NOACCENT,
    "Third"  VARCHAR COLLATE NOCASE.NOACCENT
);

INSERT INTO course.SingleCollation SELECT * FROM course.Collations;

SELECT * FROM course.SingleCollation;

SELECT
    CASE WHEN "First" = "Second" THEN 'Equal!' ELSE 'Not Equal!' END AS "Binary to CI",
    CASE WHEN "First" = "Third"  THEN 'Equal!' ELSE 'Not Equal!' END AS "Binary to AI",
    CASE WHEN "Second" = "Third" THEN 'Equal!' ELSE 'Not Equal!' END AS "CI to AI"
FROM course.SingleCollation;

-- With the collation "binary" (compare the bytes, the default for text with no collation), the same
-- three values give a different answer: the text is not the same, so no pair is Equal.
-- COLLATE "binary" on both sides of each test also removes the conflict of the two collations.
SELECT
    CASE WHEN "Binary" COLLATE "binary" = "CaseInsensitive" COLLATE "binary" THEN 'Equal!' ELSE 'Not Equal!' END AS "Binary to CI",
    CASE WHEN "Binary" COLLATE "binary" = "AccentInsensitive" COLLATE "binary" THEN 'Equal!' ELSE 'Not Equal!' END AS "Binary to AI",
    CASE WHEN "CaseInsensitive" COLLATE "binary" = "AccentInsensitive" COLLATE "binary" THEN 'Equal!' ELSE 'Not Equal!' END AS "CI to AI"
FROM course.Collations;
