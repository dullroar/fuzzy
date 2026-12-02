-- Run me when: you do the phone numbers lesson. Run Course/00-Setup-Scripts.sql first
-- (from the repository root). Then run this file in DuckDB.

-- See what we got.
SELECT Phone FROM course.Customer ORDER BY Phone;

-- No apparent dups - but we can see them if we look in the results.
SELECT DISTINCT Phone FROM course.Customer ORDER BY Phone;

-- Normalize 'em!
SELECT DISTINCT
    CASE
        WHEN Phone IS NULL THEN ''
        WHEN length(Phone) < 10 THEN ''
        ELSE left(replace(translate(Phone, '()-', '   '), ' ', ''), 10)
    END AS "Normalized Phone"
FROM course.Customer
ORDER BY 1;

-- Now we can do useful things like matching or extracting parts for stats.
-- Note using the functions in the GROUP BY and ORDER BY instead of a further
-- CTE.
WITH NormalizedPhones
AS
(
    SELECT
        CASE
            WHEN Phone IS NULL THEN ''
            WHEN length(Phone) < 10 THEN ''
            ELSE left(replace(translate(Phone, '()-', '   '), ' ', ''), 10)
        END AS "NormalizedPhone"
    FROM course.Customer
)
SELECT
    left(NormalizedPhone, 3) AS "Area Code",
    count(*)                 AS "Total"
FROM NormalizedPhones
GROUP BY left(NormalizedPhone, 3)
ORDER BY count(*) DESC, left(NormalizedPhone, 3);
