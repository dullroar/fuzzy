-- Run me when: you review CASE. Run Course/00-Setup-Scripts.sql first (from the repository root).

-- Simple CASE with a single test.
-- SQL Server has ISNUMERIC. DuckDB has no such function. try_cast gives NULL when the text is
-- not a number, so "try_cast(...) IS NOT NULL" asks the same question with a clearer answer.
SELECT DISTINCT
    Street,
    CASE try_cast(left(Street, 1) AS INTEGER) IS NOT NULL
        WHEN true THEN 'Starts w/Street #'
        ELSE 'Invalid Street #?'
    END AS "Checking for Street #"
FROM course.Customer
ORDER BY 2, Street;

-- It's a very complicated CASE, Maude!
-- We will cover the functions shown later. CHARINDEX is instr in DuckDB.
SELECT DISTINCT
    LastName,
    CASE
        WHEN right(LastName, 2) IN ('Jr', 'Sr')
            OR instr(LastName, ',') > 0 THEN 'Name has a suffix'
        WHEN instr(LastName, ' ') > 0   THEN 'Multiple last names?'
        WHEN instr(LastName, '-') > 0   THEN 'Hyphenated name'
        WHEN LastName IN ('Dave', 'Jim', 'Mike', 'Pat')
                                        THEN 'Common first name! Is it correct?'
        ELSE                                 'Normal surname'
    END                                      AS "Checking Last Name for Validity"
FROM course.Customer
ORDER BY 2, LastName;
