-- Run me when: you review aggregate functions. Run Course/00-Setup-Scripts.sql first
-- (from the repository root).

-- NOT ALL OF THEM - NOT EVEN CLOSE! See book/SQL docs.

-- COUNT.
SELECT
    COUNT(*)            AS "# of Rows",
    COUNT(ZIP)          AS "# of non-NULL ZIP Values",
    COUNT(DISTINCT ZIP) AS "# of DISTINCT ZIP Values"
FROM course.Customer;

-- Other aggregate functions.
-- MIN and MAX.
SELECT
    MIN(State) AS "MIN State", -- Doesn't have to be numeric
    MAX(State) AS "MAX State"  -- ditto
FROM course.Customer;

-- SUM and AVG (and CAST).
-- SQL Server cuts off the decimals when it averages an INT column, so its answer for the
-- first AVG is 2. DuckDB gives 2.666..., and CAST rounds it to 2.67.
SELECT
    SUM(TotalPurchases)                                           AS "Tot Transactions",
    CAST(AVG(TotalPurchases) AS DECIMAL(12, 2))                   AS "Avg Trans/Cust",
    SUM(TotalSpent)                                               AS "Tot Sales Rev",
    CAST(AVG(TotalSpent) AS DECIMAL(12, 2))                       AS "Avg Amt/Cust",
    CAST(SUM(TotalSpent) / SUM(TotalPurchases) AS DECIMAL(12, 2)) AS "Avg Amt/Trans"
FROM course.Customer;

SELECT
    State,
    COUNT(*) AS Total
FROM course.Customer
GROUP BY State
ORDER BY 2 DESC, State;

SELECT
    State,
    ZIP,
    COUNT(*) AS Total
FROM course.Customer
GROUP BY State, ZIP
ORDER BY Total, State, ZIP;
