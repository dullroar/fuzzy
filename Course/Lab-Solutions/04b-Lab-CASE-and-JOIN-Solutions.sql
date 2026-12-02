-- Run me when: you want to check your answers to the CASE and JOIN lab. Run
-- Course/00-Setup-Scripts.sql first (from the repository root).

-- Sometimes we want to call out missing data so it can be corrected before
-- proceeding.
-- Given the Customer table:
SELECT * FROM course.Customer ORDER BY LastName, FirstName, Street, City, State;

-- EXERCISE 1: The Exceptions CTE, one row for each missing attribute.
-- EXERCISE 2: The Categories CTE.
-- EXERCISE 3: INNER JOIN Categories back to Customer.
-- EXERCISE 4: Change the INNER to a LEFT OUTER.

-- SOLUTION 1:
WITH Exceptions
AS
(
    SELECT LastName, FirstName, 'Street'         AS "Attribute" FROM course.Customer WHERE Street         IS NULL
    UNION
    SELECT LastName, FirstName, 'City'           AS "Attribute" FROM course.Customer WHERE City           IS NULL
    UNION
    SELECT LastName, FirstName, 'State'          AS "Attribute" FROM course.Customer WHERE State          IS NULL
    UNION
    SELECT LastName, FirstName, 'ZIP'            AS "Attribute" FROM course.Customer WHERE ZIP            IS NULL
    UNION
    SELECT LastName, FirstName, 'Phone'          AS "Attribute" FROM course.Customer WHERE Phone          IS NULL
    UNION
    SELECT LastName, FirstName, 'TotalPurchases' AS "Attribute" FROM course.Customer WHERE TotalPurchases IS NULL
    UNION
    SELECT LastName, FirstName, 'TotalSpent'     AS "Attribute" FROM course.Customer WHERE TotalSpent     IS NULL
)
SELECT * FROM Exceptions ORDER BY LastName, FirstName, Attribute;

-- SOLUTION 2:
WITH Exceptions
AS
(
    SELECT LastName, FirstName, 'Street'         AS "Attribute" FROM course.Customer WHERE Street         IS NULL
    UNION
    SELECT LastName, FirstName, 'City'           AS "Attribute" FROM course.Customer WHERE City           IS NULL
    UNION
    SELECT LastName, FirstName, 'State'          AS "Attribute" FROM course.Customer WHERE State          IS NULL
    UNION
    SELECT LastName, FirstName, 'ZIP'            AS "Attribute" FROM course.Customer WHERE ZIP            IS NULL
    UNION
    SELECT LastName, FirstName, 'Phone'          AS "Attribute" FROM course.Customer WHERE Phone          IS NULL
    UNION
    SELECT LastName, FirstName, 'TotalPurchases' AS "Attribute" FROM course.Customer WHERE TotalPurchases IS NULL
    UNION
    SELECT LastName, FirstName, 'TotalSpent'     AS "Attribute" FROM course.Customer WHERE TotalSpent     IS NULL
),
Categories
AS
(
    SELECT
        LastName,
        FirstName,
        Attribute,
        CASE
            WHEN Attribute = 'Street'         THEN 'Address'
            WHEN Attribute = 'City'           THEN 'Address'
            WHEN Attribute = 'State'          THEN 'Address'
            WHEN Attribute = 'ZIP'            THEN 'Address'
            WHEN Attribute = 'Phone'          THEN Attribute -- :)
            WHEN Attribute = 'TotalPurchases' THEN 'Sales'
            WHEN Attribute = 'TotalSpent'     THEN 'Sales'
            ELSE                                   'Unknown'
        END AS "Category"
    FROM Exceptions
)
SELECT * FROM Categories ORDER BY LastName, FirstName, Attribute;

-- SOLUTION 3: INNER JOIN. Only customers with missing data stay.
WITH Exceptions
AS
(
    SELECT LastName, FirstName, 'Street'         AS "Attribute" FROM course.Customer WHERE Street         IS NULL
    UNION
    SELECT LastName, FirstName, 'City'           AS "Attribute" FROM course.Customer WHERE City           IS NULL
    UNION
    SELECT LastName, FirstName, 'State'          AS "Attribute" FROM course.Customer WHERE State          IS NULL
    UNION
    SELECT LastName, FirstName, 'ZIP'            AS "Attribute" FROM course.Customer WHERE ZIP            IS NULL
    UNION
    SELECT LastName, FirstName, 'Phone'          AS "Attribute" FROM course.Customer WHERE Phone          IS NULL
    UNION
    SELECT LastName, FirstName, 'TotalPurchases' AS "Attribute" FROM course.Customer WHERE TotalPurchases IS NULL
    UNION
    SELECT LastName, FirstName, 'TotalSpent'     AS "Attribute" FROM course.Customer WHERE TotalSpent     IS NULL
),
Categories
AS
(
    SELECT
        LastName,
        FirstName,
        Attribute,
        CASE
            WHEN Attribute = 'Street'         THEN 'Address'
            WHEN Attribute = 'City'           THEN 'Address'
            WHEN Attribute = 'State'          THEN 'Address'
            WHEN Attribute = 'ZIP'            THEN 'Address'
            WHEN Attribute = 'Phone'          THEN Attribute -- :)
            WHEN Attribute = 'TotalPurchases' THEN 'Sales'
            WHEN Attribute = 'TotalSpent'     THEN 'Sales'
            ELSE                                   'Unknown'
        END AS "Category"
    FROM Exceptions
)
SELECT
    Cust.*,
    Cat.Attribute,
    Cat.Category
FROM course.Customer AS Cust
INNER JOIN Categories AS Cat ON
    Cust.LastName = Cat.LastName
    AND Cust.FirstName = Cat.FirstName
ORDER BY Cust.LastName, Cust.FirstName, Cat.Attribute;

-- SOLUTION 4: LEFT OUTER JOIN. Every customer stays. A customer with no missing data has
-- NULL in Attribute and Category. Edwina has two rows, so there are 11 rows, not 10.
WITH Exceptions
AS
(
    SELECT LastName, FirstName, 'Street'         AS "Attribute" FROM course.Customer WHERE Street         IS NULL
    UNION
    SELECT LastName, FirstName, 'City'           AS "Attribute" FROM course.Customer WHERE City           IS NULL
    UNION
    SELECT LastName, FirstName, 'State'          AS "Attribute" FROM course.Customer WHERE State          IS NULL
    UNION
    SELECT LastName, FirstName, 'ZIP'            AS "Attribute" FROM course.Customer WHERE ZIP            IS NULL
    UNION
    SELECT LastName, FirstName, 'Phone'          AS "Attribute" FROM course.Customer WHERE Phone          IS NULL
    UNION
    SELECT LastName, FirstName, 'TotalPurchases' AS "Attribute" FROM course.Customer WHERE TotalPurchases IS NULL
    UNION
    SELECT LastName, FirstName, 'TotalSpent'     AS "Attribute" FROM course.Customer WHERE TotalSpent     IS NULL
),
Categories
AS
(
    SELECT
        LastName,
        FirstName,
        Attribute,
        CASE
            WHEN Attribute = 'Street'         THEN 'Address'
            WHEN Attribute = 'City'           THEN 'Address'
            WHEN Attribute = 'State'          THEN 'Address'
            WHEN Attribute = 'ZIP'            THEN 'Address'
            WHEN Attribute = 'Phone'          THEN Attribute -- :)
            WHEN Attribute = 'TotalPurchases' THEN 'Sales'
            WHEN Attribute = 'TotalSpent'     THEN 'Sales'
            ELSE                                   'Unknown'
        END AS "Category"
    FROM Exceptions
)
SELECT
    Cust.*,
    Cat.Attribute,
    Cat.Category
FROM course.Customer AS Cust
LEFT OUTER JOIN Categories AS Cat ON
    Cust.LastName = Cat.LastName
    AND Cust.FirstName = Cat.FirstName
ORDER BY Cust.LastName, Cust.FirstName, Cat.Attribute;

-- Note duplicates: Edwina is in two rows, one for each missing attribute.
