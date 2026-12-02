-- Run me when: you review string functions. Run Course/00-Setup-Scripts.sql first
-- (from the repository root).
-- Names: CHARINDEX is instr, LEN is length, and PATINDEX has no twin. For a fixed piece of text,
-- instr (or LIKE) does the job. For a real pattern, use regexp_matches or regexp_extract.

-- Note the real start of functions-calling-functions-calling-functions.
-- It ain't pure "functional programming," but in a highly set-oriented
-- language like SQL, it is often a necessary approach.

-- CHARINDEX and PATINDEX.
SELECT
    LastName,
    CASE WHEN instr(LastName, ',') > 0 THEN 'Yes' ELSE 'No' END AS "Name suffix?",
    CASE WHEN LastName LIKE '%Jr%' THEN 'Yes' ELSE 'No' END     AS "Father issues?"
FROM course.Customer
ORDER BY LastName, FirstName;

-- Basic string parsing stuff. Playing with names.
SELECT
    LastName,
    FirstName,
    length(FirstName)                                 AS "First Name Length",
    left(FirstName, 1)                                AS "First initial",
    CASE instr(LastName, ', ')
        WHEN 0 THEN ''
        ELSE right(LastName, length(LastName) - instr(LastName, ', ') - 1)
    END                                               AS "Suffix"
FROM course.Customer
ORDER BY LastName, FirstName;

-- Basic string parsing stuff. Playing with addresses.
SELECT
    Street,
    left(Street, instr(Street, ' ') - 1)              AS "Street #",
    /*
        Cute but useful trick to get the last element
        from a string of elements delimted by the same
        character. The result keeps the space before it.
    */
    right(Street, instr(reverse(Street), ' '))        AS "Street Type",
    /*
        The middle: start after the first space, and stop before the last space.
    */
    substring(Street,
              instr(Street, ' ') + 1,
              length(Street) -
              instr(Street, ' ') -
              instr(reverse(Street), ' '))            AS "Street Name"
FROM course.Customer
ORDER BY Street;

-- REPLACE and TRANSLATE, our "normalization" friends! We will discuss why in
-- a bit.
SELECT
    LastName                                                   AS "Last Name",
    City,
    replace(translate(LastName, '''-.,', '    '), ' ', '')      AS "Normalized Last Name",
    replace(translate(City, '''-.,', '    '), ' ', '')          AS "Normalized City"
FROM course.Customer
ORDER BY LastName, City;
