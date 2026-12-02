-- Run me when: you do the XML demo. Run Course/00-Setup-Scripts.sql first (from the repository root).
-- DuckDB has no USE and no GO. Each statement ends with a semicolon.

-- DuckDB has no XML type. The XML is text in a VARCHAR column, so a click shows the text only.
SELECT * FROM course.XMLDemo;

-- SQL Server kept its catalog in sys.columns, sys.tables and sys.systypes. DuckDB has
-- information_schema.columns. It has no max_length for VARCHAR: the length column is NULL,
-- because a DuckDB VARCHAR has no declared maximum.
SELECT
    table_name                AS "Table name",
    column_name               AS "Column name",
    data_type                 AS "Type name",
    character_maximum_length  AS "Max data length"
FROM information_schema.columns
WHERE
    table_schema = 'course'
    AND column_name = 'ImportLine'
ORDER BY table_name;

-- SQL data from XML data, et voila! SQL Server had a native XML type and the .value() method.
-- DuckDB has no XML parser. regexp_extract reads the text: group 1 is the text between the tags,
-- and only the first match is returned, like the [1] in the original XPath.
SELECT
    regexp_extract(ImportLine, '<LastName>(.*?)</LastName>', 1)   AS "LastName",
    regexp_extract(ImportLine, '<FirstName>(.*?)</FirstName>', 1) AS "FirstName"
FROM course.XMLDemo;

-- Hint: You can do similar with JSON data! Let's do that for the lab!
