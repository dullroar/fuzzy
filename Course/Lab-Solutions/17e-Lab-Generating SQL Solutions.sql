-- Run me when: you want to check your answer to the generating-SQL lab. Run Course/00-Setup-Scripts.sql
-- first (from the repository root).

-- First, we are going to generate SQL to generate SQL to generate SQL to...
-- Bwahahahaha - no, we're not. We're just going to play with the simplest
-- of the concepts, generating SELECTs. Because we can.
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
-- Original defects fixed: the solution had an unused CTE (FirstThreeColumns), a repeated WHERE,
-- and UNION where UNION ALL is meant. LIMIT has to follow ORDER BY, so the first row has no
-- LIMIT and the second row ends the statement.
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
),
FirstTable
AS
(
    SELECT TableSchema, TableOrViewName
    FROM TablesAndViews
    ORDER BY TableSchema, TableOrViewName
    LIMIT 1
),
FirstTableColumns
AS
(
    SELECT C.*
    FROM ColumnNames AS C
    INNER JOIN FirstTable AS F ON
        C.TableSchema = F.TableSchema
        AND C.TableOrViewName = F.TableOrViewName
),
GeneratedSelect
AS
(
    SELECT
        1 AS "StatementNumber",
        'SELECT "' ||
        string_agg(ColumnName, '", "' ORDER BY ColumnId) ||
        '" FROM ' || any_value(TableSchema) || '.' || any_value(TableOrViewName) AS "-- Generated SQL"
    FROM FirstTableColumns
), -- SELECT * FROM GeneratedSelect
GeneratedOrderBy
AS
(
    SELECT
        2 AS "StatementNumber",
        ' ORDER BY "' ||
        string_agg(ColumnName, '", "' ORDER BY ColumnId) ||
        '" LIMIT 10;' AS "-- Generated SQL"
    FROM FirstTableColumns
    WHERE ColumnId <= 2
), -- SELECT * FROM GeneratedOrderBy
GenerateCompleteQuery
AS
(
    SELECT * FROM GeneratedSelect
    UNION ALL
    SELECT * FROM GeneratedOrderBy
)
SELECT "-- Generated SQL" FROM GenerateCompleteQuery
ORDER BY StatementNumber;
