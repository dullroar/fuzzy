-- Run me when: you do the scoring lesson. Run Course/00-Setup-Scripts.sql first
-- (from the repository root). Then run this file in DuckDB.
-- The setup script makes the view course.EnhancedCustomer (the cleaned customers of lesson 13).
-- DuckDB has string_agg(x, ', ' ORDER BY x) where SQL Server has STRING_AGG(...) WITHIN GROUP (ORDER BY x).
-- upper() makes the suffix test ('JR' matches 'Jr') give the result you expect.

-- Score: a simple number that implies the strength of a given
-- match based on the sum of the matching attributes (columns).
-- Marketing (it's always Marketing) asks, "Do any of these
-- people in this marketing list we bought match our customers?"
-- Simple question, right?
SELECT * FROM course.MarketingList ORDER BY LastName, FirstName;

-- Ringer: The marketing list is actually all the same people in our customer table.
-- How well do we match with just a naive match?
-- We're ignoring NULLs to make the comparisons easier.
SELECT
    C.*
FROM course.Customer C
INNER JOIN course.MarketingList M ON
    C.LastName = M.LastName
    AND C.FirstName = M.FirstName
    AND C.Street = M.Street
    AND C.City = M.City
    AND C.State = M.State
    AND C.ZIP = M.ZIP
    AND C.Phone = M.Phone;

-- Not too good - can we do better? Remember our "normalization" exercise?
-- Let's use that - I made a view for it called EnhancedCustomer. But we need
-- to do the same cleanup on the MarketingList side, too.
WITH NormalizedMarketingList
AS
(
    SELECT
        replace(translate(LastName, '''-.,', '    '), ' ', '')      AS "LastName",
        left(FirstName, 1)                                          AS "FirstInitial",
        left(replace(translate(Street, '.,-', '   '), ' ', ''), 10) AS "Street",
        replace(translate(City, '''-.,', '    '), ' ', '')          AS "City",
        coalesce(State, '')                                         AS "State",     -- Users hate NULLs
        coalesce(ZIP, '')                                           AS "ZIP",
        CASE
            WHEN Phone IS NULL THEN ''
            WHEN length(Phone) < 10 THEN ''
            ELSE left(replace(translate(Phone, '()-', '   '), ' ', ''), 10)
        END                                                         AS "Phone"
    FROM course.MarketingList
),
-- ETL Step 2 - Enhance the data by pulling out elements for separate consideration.
EnhancedMarketingList
AS
(
    SELECT
        CASE
            WHEN upper(right(LastName, 2)) IN ('II', 'JR', 'SR')
                THEN left(LastName, length(LastName) - 2)
            WHEN upper(right(LastName, 3)) IN ('III')
                THEN left(LastName, length(LastName) - 3)
            ELSE LastName
        END                                               AS "LastName",
        CASE
            WHEN upper(right(LastName, 2)) IN ('II', 'JR', 'SR')
                THEN right(LastName, 2)
            WHEN upper(right(LastName, 3)) IN ('III')
                THEN right(LastName, 3)
            ELSE ''
        END                                               AS "Suffix",
        FirstInitial,
        Street,
        City,
        State,
        ZIP,
        left(Phone, 3)                                    AS "Area Code",
        Phone
    FROM NormalizedMarketingList
)
SELECT
    C.*
FROM course.EnhancedCustomer C
INNER JOIN EnhancedMarketingList M ON
    C.LastName = M.LastName
    AND C.FirstInitial = M.FirstInitial
    AND C.Street = M.Street
    AND C.City = M.City
    AND C.State = M.State
    AND C.ZIP = M.ZIP
    AND C.Phone = M.Phone;

-- Can we do better? Can we show some close matches that may be "good" enough?
-- Yes, we can! Let's redo how we do matches.
WITH NormalizedMarketingList
AS
(
    SELECT
        replace(translate(LastName, '''-.,', '    '), ' ', '')      AS "LastName",
        left(FirstName, 1)                                          AS "FirstInitial",
        left(replace(translate(Street, '.,-', '   '), ' ', ''), 10) AS "Street",
        replace(translate(City, '''-.,', '    '), ' ', '')          AS "City",
        coalesce(State, '')                                         AS "State",     -- Users hate NULLs
        coalesce(ZIP, '')                                           AS "ZIP",
        CASE
            WHEN Phone IS NULL THEN ''
            WHEN length(Phone) < 10 THEN ''
            ELSE left(replace(translate(Phone, '()-', '   '), ' ', ''), 10)
        END                                                         AS "Phone"
    FROM course.MarketingList
),
-- ETL Step 2 - Enhance the data by pulling out elements for separate consideration.
EnhancedMarketingList
AS
(
    SELECT
        CASE
            WHEN upper(right(LastName, 2)) IN ('II', 'JR', 'SR')
                THEN left(LastName, length(LastName) - 2)
            WHEN upper(right(LastName, 3)) IN ('III')
                THEN left(LastName, length(LastName) - 3)
            ELSE LastName
        END                                               AS "LastName",
        CASE
            WHEN upper(right(LastName, 2)) IN ('II', 'JR', 'SR')
                THEN right(LastName, 2)
            WHEN upper(right(LastName, 3)) IN ('III')
                THEN right(LastName, 3)
            ELSE ''
        END                                               AS "Suffix",
        FirstInitial,
        Street,
        City,
        State,
        ZIP,
        left(Phone, 3)                                    AS "Area Code",
        Phone
    FROM NormalizedMarketingList
),
ScoreMatches
AS
(
    -- Note UNION. Important to drop dups to not overscore, below.
    SELECT 'LastName' AS "Attribute", LastName AS "Value", 1 AS "Score"
    FROM course.EnhancedCustomer WHERE LastName IN (SELECT LastName FROM EnhancedMarketingList)
    UNION
    SELECT 'FirstInitial', FirstInitial, 1
    FROM course.EnhancedCustomer WHERE FirstInitial IN (SELECT FirstInitial FROM EnhancedMarketingList)
    UNION
    SELECT 'Street', Street, 1
    FROM course.EnhancedCustomer WHERE Street IN (SELECT Street FROM EnhancedMarketingList)
    UNION
    -- We skipped City and State! Why? Tuning!
    SELECT 'ZIP', ZIP, 1
    FROM course.EnhancedCustomer WHERE ZIP IN (SELECT ZIP FROM EnhancedMarketingList)
    UNION
    SELECT 'Phone', Phone, 1
    FROM course.EnhancedCustomer WHERE Phone IN (SELECT Phone FROM EnhancedMarketingList)
) -- SELECT * FROM ScoreMatches ORDER BY Attribute, Value -- Show this to explain.
SELECT
    C.LastName,
    C.FirstInitial,
    C.Street,
    C.City,
    C.ZIP,
    C.State,
    C.Phone,
    sum(S.Score)                                   AS "TotalScore",
    string_agg(S.Attribute, ', ' ORDER BY S.Attribute) AS "Reasons"
FROM course.EnhancedCustomer C
-- Note ORs!
LEFT OUTER JOIN ScoreMatches S ON
    (S.Attribute = 'LastName' AND C.LastName = S.Value)
    OR (S.Attribute = 'FirstInitial' AND C.FirstInitial = S.Value)
    OR (S.Attribute = 'Street' AND C.Street = S.Value)
    OR (S.Attribute = 'ZIP' AND C.ZIP = S.Value)
    OR (S.Attribute = 'Phone' AND C.Phone = S.Value)
GROUP BY C.LastName, C.FirstInitial, C.Street, C.City, C.ZIP, C.State, C.Phone
ORDER BY 8 DESC, C.LastName, C.FirstInitial, C.Street, C.City, C.Phone;
