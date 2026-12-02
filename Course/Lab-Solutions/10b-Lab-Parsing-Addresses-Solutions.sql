-- Run me when: you want to check your answer to the parsing addresses lab. Run
-- Course/00-Setup-Scripts.sql first (from the repository root).
-- DuckDB has strpos(text, part) for CHARINDEX, reverse(text) for REVERSE, substring(text, start, length)
-- for SUBSTRING, and try_cast(x AS INTEGER) (NULL, not an error, when x is not a number) in place of ISNUMERIC.
-- Text compare in DuckDB is case sensitive. regexp_replace with the flag 'i' ignores case.

-- Ultimately I think normalization and truncation are the way
-- to go for matching on street addresses. But sometimes you have
-- to enhance the data for data quality purposes. There are vendors
-- that do a great job at this - if you can afford them, USE THEM.
-- However, sometimes you are getting one-offs or are working on
-- a project that doesn't have a large budget for such things. We
-- don't have to be victims, and can still make our data better!
-- Consider the following:
SELECT Street FROM course.Customer ORDER BY Street;

-- EXERCISE 1:
-- 1. Convert words for all digits ("One", "Two", etc.) to their numeric form.
--    Change a whole word only: "Stone" is not "St1".
-- 2. Extract the following columns from the street addresses - you can use
--    CAST to get the data types:
--    a. StreetNumber INT - e.g. 123
--    b. StreetName VARCHAR - e.g., Main
--    c. StreetType VARCHAR - e.g., St (this should be normalized to standard abbreviations)
-- 3. Create a report showing the following:
--    a. The original address (as it is in the table, before step 1), plus:
--    b. The above three columns with appropriate values, or:
--    b. NULL for those three columns and an error message if the address didn't convert.
-- CHECK: 10 rows. The columns are the original address, StreetNumber, StreetName, StreetType and
-- ErrorMessage. Exactly 1 row has an error message, and its StreetNumber, StreetName and StreetType are NULL.
-- The street type of every other row is one of Ave, Ln, St or Way.

-- SOLUTION 1:
WITH ConvertWordsToNumbers
AS
(
    -- A naive chain of REPLACE calls changes text inside a word: 'NINETEEN STONE AVE' becomes
    -- '9TEEN ST1 AVE'. The pattern \b means "the edge of a word", so only a whole word changes.
    -- The flag 'gi' means every match, and ignore case ('One' and 'ONE' both match).
    SELECT
        Street AS "OriginalStreet",
        regexp_replace(
            regexp_replace(
                regexp_replace(
                    regexp_replace(
                        regexp_replace(
                            regexp_replace(
                                regexp_replace(
                                    regexp_replace(
                                        regexp_replace(
                                            regexp_replace(Street, '\bzero\b', '0', 'gi'),
                                                '\bone\b', '1', 'gi'),
                                            '\btwo\b', '2', 'gi'),
                                        '\bthree\b', '3', 'gi'),
                                    '\bfour\b', '4', 'gi'),
                                '\bfive\b', '5', 'gi'),
                            '\bsix\b', '6', 'gi'),
                        '\bseven\b', '7', 'gi'),
                    '\beight\b', '8', 'gi'),
                '\bnine\b', '9', 'gi')
            AS "Street"
    FROM course.Customer
), -- SELECT * FROM ConvertWordsToNumbers
NormalizeStreetTypes
AS
(
    -- We coulda added all these replaces above, too! :) But think of each CTE as an "ETL"
    -- or "map/reduce." A trailing word only, so 'Lane' in a name ('Lanewood Dr') stays.
    SELECT
        OriginalStreet,
        regexp_replace(
            regexp_replace(
                regexp_replace(Street, ' Street$', ' St'),
                ' Lane$', ' Ln'),
            ' Route$', ' Rte')
            AS "Street"
    FROM ConvertWordsToNumbers
), -- SELECT * FROM NormalizeStreetTypes
SplitStreet
AS
(
    -- The first word is the number, and the last word is the type. A name with no space has
    -- no number: strpos gives 0 and the first word is the whole text.
    SELECT
        OriginalStreet,
        Street,
        try_cast(CASE WHEN strpos(Street, ' ') > 0 THEN left(Street, strpos(Street, ' ') - 1) END AS INTEGER)
            AS "Number",
        CASE WHEN strpos(Street, ' ') > 0 THEN right(Street, strpos(reverse(Street), ' ') - 1) END
            AS "Type"
    FROM NormalizeStreetTypes
)
SELECT
    OriginalStreet AS "Street",
    CASE WHEN Number IS NOT NULL AND Type IN ('Ave', 'Ln', 'St', 'Way') THEN Number END
        AS "StreetNumber",
    CASE
        WHEN Number IS NOT NULL AND Type IN ('Ave', 'Ln', 'St', 'Way')
            THEN substring(Street, strpos(Street, ' ') + 1,
                           length(Street) - strpos(Street, ' ') - strpos(reverse(Street), ' '))
    END AS "StreetName",
    CASE WHEN Number IS NOT NULL AND Type IN ('Ave', 'Ln', 'St', 'Way') THEN Type END
        AS "StreetType",
    CASE
        WHEN Number IS NULL AND coalesce(Type, '') NOT IN ('Ave', 'Ln', 'St', 'Way')
            THEN 'Invalid street number. Invalid street type.'
        WHEN Number IS NULL THEN 'Invalid street number.'
        WHEN Type NOT IN ('Ave', 'Ln', 'St', 'Way') THEN 'Invalid street type.'
        ELSE ''
    END AS "ErrorMessage"
FROM SplitStreet
ORDER BY OriginalStreet;
