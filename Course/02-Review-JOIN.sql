-- Run me when: you review JOIN. Run Course/00-Setup-Scripts.sql first (from the repository root).

-- INNER JOIN.
-- Street breaks the ties in the ORDER BY: two states have more than one street.
SELECT DISTINCT
    C.Street,
    C.City,
    A.StateOrProvince
FROM course.Customer AS C
INNER JOIN ref.PostalAbbreviations AS A ON
    C.State = A.Abbreviation
ORDER BY A.StateOrProvince, C.Street;

-- The old comma join (an implicit join: the WHERE clause does the work of ON).
-- The result is the same as the INNER JOIN above.
SELECT DISTINCT
    C.Street,
    C.City,
    A.StateOrProvince
FROM course.Customer AS C,
ref.PostalAbbreviations AS A
WHERE
    C.State = A.Abbreviation
ORDER BY A.StateOrProvince, C.Street;

-- OUTER JOIN.
SELECT
    COUNT(P.StateOrProvince) AS "# States w/o Customers"
FROM ref.PostalAbbreviations AS P
LEFT OUTER JOIN course.Customer AS C ON
    P.Abbreviation = C.State
WHERE
    C.State IS NULL;
