-- Run me when: you do the generating-SQL lab. Run Course/Lab-Files-For-Students/00-Setup-Scripts.sql first (from the repository root).
-- Write your answer below the exercise, and run it in DuckDB.

-- First, we are going to generate SQL to generate SQL to generate SQL to...
-- Bwahahahaha - no, we're not. We're just going to play with the simplest
-- of the concepts, generating SELECTs. Because we can.
-- SQL Server kept its catalog in sys.objects and sys.columns. DuckDB has the table functions
-- duckdb_tables(), duckdb_views() and duckdb_columns(). Its LIMIT is the SQL Server TOP.
-- Consider again the following from the demo - we will only look at
-- the first table or view, in the order of its name.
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
),
ColumnNames
AS
(
    SELECT
        T.TableSchema,
        T.TableOrViewName,
        C.column_name  AS ColumnName,
        C.column_index AS ColumnId
    FROM duckdb_columns() AS C
    INNER JOIN TablesAndViews AS T ON
        C.schema_name = T.TableSchema
        AND C.table_name = T.TableOrViewName
)
SELECT
    'SELECT "' ||
    string_agg(ColumnName, '", "' ORDER BY ColumnId) ||
    '" FROM ' || TableSchema || '.' || TableOrViewName || ' LIMIT 10;'
    AS "-- Generated SELECT Statement!"
FROM ColumnNames
GROUP BY TableSchema, TableOrViewName
ORDER BY TableSchema, TableOrViewName
LIMIT 1;

-- Exercise 1:
-- 1. Add an ORDER BY that consists of the first two column names. Do not hard code
--    the column names! You must obtain them from the catalog!
-- CHECK: two rows with the column "-- Generated SQL". Row 1 is the SELECT of the first table,
-- with no LIMIT. Row 2 starts with ORDER BY, names the first two columns of that table, and
-- ends with LIMIT 10;. Put the two rows one after the other: the text runs and gives 10 rows.
