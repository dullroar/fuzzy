-- Run me when: you review the system functions. Run Course/00-Setup-Scripts.sql first
-- (from the repository root).

SELECT LastName, TotalPurchases FROM course.Customer ORDER BY LastName, FirstName;

-- ISNULL function vs. COALESCE expression.
-- DuckDB has COALESCE. It also has ifnull, which does what ISNULL does.
SELECT
    LastName,
    COALESCE(TotalPurchases, 0) AS "Replace NULLs this way",
    ifnull(TotalPurchases, 0)   AS "Or replace them this way"
FROM course.Customer
ORDER BY LastName, FirstName;

-- The following is all lifted right out of the book.
-- ISNUMERIC.
-- DuckDB has no ISNUMERIC. try_cast(... AS DOUBLE) IS NOT NULL asks if the text is a number.
-- The SQL Server answer for each column is in the comment. DuckDB says no to '$100.00'.
-- Note: DuckDB also reads 'NaN' and 'inf' as numbers.
SELECT
    try_cast(123 AS DOUBLE) IS NOT NULL       AS "Unsurprising",                          -- SQL Server 1
    try_cast('1E3' AS DOUBLE) IS NOT NULL     AS "Sci Notation Is Numeric",               -- SQL Server 1
    try_cast('1.0' AS DOUBLE) IS NOT NULL     AS "As Is Decimal",                         -- SQL Server 1
    try_cast('-1.0E-3' AS DOUBLE) IS NOT NULL AS "Neg #s and Exponents Are Numeric",      -- SQL Server 1
    /*
    Maybe this one is surprising to you? It originally was to me!
    SQL Server says 1 for currency. DuckDB says false.
    */
    try_cast('$100.00' AS DOUBLE) IS NOT NULL AS "Currency Is, Too";                      -- SQL Server 1

-- Fun with ISNUMERIC. Most of these are NOT documented!
-- The joke in the column names is that SQL Server says 1 (numeric) for the first five values,
-- and 0 for the last three. DuckDB says false for every one of them.
SELECT
    try_cast('-' AS DOUBLE) IS NOT NULL          AS "Wha?",
    try_cast('.' AS DOUBLE) IS NOT NULL          AS "Oh, No!",
    try_cast('+' AS DOUBLE) IS NOT NULL          AS "Make It Stop!",
    try_cast('$' AS DOUBLE) IS NOT NULL          AS "Bwahahaha!",
    try_cast(',' AS DOUBLE) IS NOT NULL          AS "Because Europe",
    try_cast('/' AS DOUBLE) IS NOT NULL          AS "Only Unary Operators",
    try_cast('0xABCEDF' AS DOUBLE) IS NOT NULL   AS "Hex Isn't Numeric?",
    try_cast('01/01/1990' AS DOUBLE) IS NOT NULL AS "Dates Neither";
