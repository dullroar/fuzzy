-- Run me when: you do the generating-SQL demo. Run Course/00-Setup-Scripts.sql first (from the repository root).
-- DuckDB has no USE and no GO. Each statement ends with a semicolon.
-- SQL Server kept its catalog in sys.objects, sys.columns and sys.systypes. DuckDB has the table
-- functions duckdb_tables(), duckdb_views() and duckdb_columns(). NOT internal leaves out the
-- DuckDB system objects, and schema_name = 'course' keeps the lists short.

-- We saw this earlier - it's cool. The generated statements end in LIMIT 10 (SQL Server: TOP 10).
-- Run the generated statements one at a time.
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
    AS "-- Generated SELECT Statements!"
FROM ColumnNames
GROUP BY TableSchema, TableOrViewName
ORDER BY TableSchema, TableOrViewName;

-- Execute the generated statements one at a time.

-- Remember, the "S" in "SQL" stands for "Structured," not "Standard."
-- Want a truly RDBMS-agnostic way to back up your data for restore elsewhere?
-- This query writes one CREATE TABLE statement for each table. DuckDB reports the full type
-- (for example DECIMAL(12,2)) in data_type, so the code needs no CASE for length, scale and
-- precision. The copies go in a schema named backup: files 17a and 17c create and fill them.
WITH Tables
AS
(
    SELECT
        schema_name AS SchemaName,
        table_name  AS TableName
    FROM duckdb_tables()
    WHERE
        NOT internal
        AND schema_name = 'course'
),
ColumnNames
AS
(
    SELECT
        T.SchemaName,
        T.TableName,
        C.column_name  AS ColumnName,
        C.column_index AS ColumnId,
        C.data_type    AS DataType,
        C.is_nullable  AS Nullable
    FROM duckdb_columns() AS C
    INNER JOIN Tables AS T ON
        C.schema_name = T.SchemaName
        AND C.table_name = T.TableName
)
SELECT
    'CREATE OR REPLACE TABLE backup.' || TableName || ' (' ||
    string_agg(
        '"' || ColumnName || '" ' || DataType ||
        CASE WHEN Nullable THEN '' ELSE ' NOT NULL' END,
        ', ' ORDER BY ColumnId) ||
    ');'                                  AS "-- Generated CREATE statements!"
FROM ColumnNames
GROUP BY SchemaName, TableName
ORDER BY SchemaName, TableName;

-- But wait! There's MORE! It was hard to write, it should be hard to read...
-- This query writes a SELECT for each table. When you run that SELECT, it writes one INSERT
-- statement for each row. chr(39) is the single quote. replace doubles each quote inside a value,
-- so O'Fallon is safe. A NULL stays NULL (a quote joined to NULL is NULL, so coalesce gives the
-- word NULL). The original replaced the text 'NULL' everywhere, which also changed a real value.
WITH Tables
AS
(
    SELECT
        schema_name AS SchemaName,
        table_name  AS TableName
    FROM duckdb_tables()
    WHERE
        NOT internal
        AND schema_name = 'course'
),
ColumnNames
AS
(
    SELECT
        T.SchemaName,
        T.TableName,
        C.column_name  AS ColumnName,
        C.column_index AS ColumnId
    FROM duckdb_columns() AS C
    INNER JOIN Tables AS T ON
        C.schema_name = T.SchemaName
        AND C.table_name = T.TableName
)
SELECT
    'SELECT ''INSERT INTO backup.' || TableName || ' VALUES('' || ' ||
    string_agg(
        'coalesce(chr(39) || replace(CAST("' || ColumnName || '" AS VARCHAR), chr(39), chr(39) || chr(39)) || chr(39), ''NULL'')',
        ' || '', '' || ' ORDER BY ColumnId) ||
    ' || '');'' AS "-- Generated INSERTs!" FROM ' || SchemaName || '.' || TableName || ' ORDER BY 1;'
                                          AS "-- Generate INSERT Statements!"
FROM ColumnNames
GROUP BY SchemaName, TableName
ORDER BY SchemaName, TableName;
