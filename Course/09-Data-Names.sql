-- Run me when: you do the names lesson. Run Course/00-Setup-Scripts.sql first
-- (from the repository root). Then run this file in DuckDB.
-- DuckDB compares text with the case it has, so upper() makes the suffix test
-- ('JR' matches 'Jr') give the result you expect. A name in double quotes can have a space.

-- Comparing apples to apples. "Normalizing data."
-- Note problems in following on name suffixes and
-- the various use/non-use of punctuation in names
-- and cities.
SELECT LastName, City FROM course.Customer ORDER BY LastName, City;

-- Let's fix them.
-- Nicely chained WITHs, CASEs functions, all lifting together!
WITH NormalizedData
AS
(
    SELECT
        LastName,
        City,
        replace(translate(LastName, '''-.,', '    '), ' ', '') AS "NormalizedLastName",
        replace(translate(City, '''-.,', '    '), ' ', '')     AS "NormalizedCity"
    FROM course.Customer
),
EnhancedData
AS
(
    SELECT
        LastName,
        City,
        CASE
            -- Hope no one has a last name of "Hawaii"! :)
            -- This is why this is for demo purposes only and not
            -- the recommended way to do suffix determination.
            -- It should be earlier in the process, perhaps in
            -- the prior CTE, but then I wouldn't have a demo!
            WHEN upper(right(NormalizedLastName, 2)) IN ('II', 'JR', 'SR')
                THEN left(NormalizedLastName, length(NormalizedLastName) - 2)
            WHEN upper(right(NormalizedLastName, 3)) IN ('III')
                THEN left(NormalizedLastName, length(NormalizedLastName) - 3)
            ELSE NormalizedLastName
        END AS "NormalizedLastName",
        CASE
            WHEN upper(right(NormalizedLastName, 2)) IN ('II', 'JR', 'SR')
                THEN right(NormalizedLastName, 2)
            WHEN upper(right(NormalizedLastName, 3)) IN ('III')
                THEN right(NormalizedLastName, 3)
            ELSE ''
        END AS "NormalizedSuffix",
        NormalizedCity
    FROM NormalizedData
)
SELECT
    NormalizedLastName AS "Last Name",
    NormalizedSuffix   AS "Suffix",
    NormalizedCity     AS "City"
FROM EnhancedData
ORDER BY LastName, City;
