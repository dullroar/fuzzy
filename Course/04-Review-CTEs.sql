-- Run me when: you review CTEs. Run Course/00-Setup-Scripts.sql first (from the repository root).

-- Simple CTE. Disambiguates duplicate addresses.
WITH Households
AS
(
    SELECT DISTINCT
        Street,
        City,
        State,
        ZIP
    FROM course.Customer
)
SELECT COUNT(*) AS "# Households"
FROM Households;

-- Of course, the same could be accomplished by a good, old-fashioned
-- sub-SELECT, like this, Note I made the required sub-SELECT alias
-- the same as the CTE name above to make the relationship explicit.
SELECT COUNT(*) AS "# Households"
FROM
(
    SELECT DISTINCT
        Street,
        City,
        State,
        ZIP
    FROM course.Customer
) AS Households;

-- CTEs and sub-SELECTs are handy for on-the-fly refinement of queries
-- but come at a run-time performance cost. If you have to do something
-- repeatedly, make it a view so the SQL optimizer has a shot at it.
-- If you don't have "DDL" access to a database, CTEs can be used to
-- "fake" views - again, at a performance cost.
-- CREATE OR REPLACE VIEW replaces DROP VIEW IF EXISTS followed by CREATE VIEW.
CREATE OR REPLACE VIEW course.Households
AS
SELECT DISTINCT
    Street,
    City,
    State,
    ZIP
FROM course.Customer;

SELECT COUNT(*) AS "# Households"
FROM course.Households;

-- Chaining CTEs: trivial example just to show it can be done and
-- the syntax. We will use it more later.
-- We will also cover generating SQL with SQL later, and why we
-- would use it.
-- SQL Server keeps its catalog in sys.objects and sys.columns. DuckDB has the table functions
-- duckdb_tables(), duckdb_views() and duckdb_columns(). internal = false leaves out the
-- DuckDB system objects, and schema_name = 'course' keeps the list short.
WITH TablesAndViews
AS
(
    SELECT
        schema_name AS TableSchema,
        table_name  AS TableOrViewName
    FROM duckdb_tables()
    WHERE
        NOT internal
        AND schema_name = 'course'
    UNION ALL
    SELECT
        schema_name,
        view_name
    FROM duckdb_views()
    WHERE
        NOT internal
        AND schema_name = 'course'
), -- SELECT * FROM TablesAndViews
ColumnNames
AS
(
    SELECT
        T.TableSchema,
        T.TableOrViewName,
        C.column_name  AS ColumnName,
        C.column_index AS ColumnId
    FROM duckdb_columns() AS C
    -- We'll talk about joins next.
    INNER JOIN TablesAndViews AS T ON
        C.schema_name = T.TableSchema
        AND C.table_name = T.TableOrViewName
)
SELECT
    'SELECT "' ||
    string_agg(ColumnName, '", "' ORDER BY ColumnId) ||
    '" FROM ' || TableSchema || '.' || TableOrViewName || ' LIMIT 10;'
    AS "-- Generated SELECT Statements!"
FROM ColumnNames
GROUP BY TableSchema, TableOrViewName
ORDER BY TableSchema, TableOrViewName;

DROP VIEW course.Households;
