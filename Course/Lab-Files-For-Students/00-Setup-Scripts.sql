-- Course setup for DuckDB. No server, no database name, no GO.
--
-- Run me when: you start the course, or after you edit a CSV in data/.
--
-- Run from the repository root. Paths are relative to that directory.
--     duckdb
--     .read Course/Lab-Files-For-Students/00-Setup-Scripts.sql
-- The tables live in memory. Close the program and they are gone. Run this file again to
-- rebuild them from the CSV files.
--
-- The original script made a CourseDB database and filled each table with INSERT statements.
-- The rows are now in CSV files, so you can edit them. Each table is in a schema:
--     course.Customer         data/course_customers.csv
--     course.MarketingList    data/course_marketing_list.csv
--     ref.PostalAbbreviations data/postal_abbreviations.csv
-- Test cases in course.Customer (the CSV keeps every one of them):
--     Jim and Lehmer are reversed. There is no ZIP code.
--     Jon and John Smith are two people (or one?).
--     No street number, or a street number that is a word.
--     Father and son at one address, a duplicate record, and Lane or Ln.
--     A suffix with and without punctuation. One phone has no area code.
--     A hyphenated last name, an apostrophe in a city, and Street or St.
--     A phone with text in it. A missing phone.
-- ZIP codes and phone numbers are text, so a leading zero stays. An empty CSV field is NULL.

-- The two files below load all the tables (course.*, ref.* and the others used by the book).
.read sql/setup/01-tables.sql
.read sql/setup/02-views.sql

SELECT * FROM course.Customer ORDER BY LastName, FirstName;

SELECT * FROM course.MarketingList ORDER BY LastName, FirstName, Street;

SELECT * FROM ref.PostalAbbreviations ORDER BY StateOrProvince;

-- The ETL view, in one place. DuckDB has no ISNULL or LEN: use coalesce and length.
-- DuckDB compares text with the case it has. SQL Server ignored case, so upper() makes the
-- suffix test ('JR' matches 'Jr') give the result you expect.
CREATE OR REPLACE VIEW course.EnhancedCustomer
AS
WITH NormalizeCustomer
AS
(
    SELECT
        replace(translate(LastName, '''-.,', '    '), ' ', '')      AS "LastName",
        left(FirstName, 1)                                          AS "FirstInitial",
        left(replace(translate(Street, '.,-', '   '), ' ', ''), 10) AS "Street",
        replace(translate(City, '''-.,', '    '), ' ', '')          AS "City",
        coalesce(State, '')                                         AS "State",     -- Users hate NULLs
        coalesce(ZIP, '')                                           AS "ZIP",
        CASE
            WHEN Phone IS NULL THEN ''
            WHEN length(Phone) < 10 THEN ''
            ELSE left(replace(translate(Phone, '()-', '   '), ' ', ''), 10)
        END                                                         AS "Phone",
        coalesce(TotalPurchases, 0)                                 AS "TotalPurchases",
        coalesce(TotalSpent, 0.0)                                   AS "TotalSpent" -- Just a different way
    FROM course.Customer
),
-- ETL Step 2 - Enhance the data by pulling out elements for separate consideration.
EnhanceCustomer
AS
(
    SELECT
        CASE
            WHEN upper(right(LastName, 2)) IN ('II', 'JR', 'SR')
                THEN left(LastName, length(LastName) - 2)
            WHEN upper(right(LastName, 3)) IN ('III')
                THEN left(LastName, length(LastName) - 3)
            ELSE LastName
        END                                               AS "LastName",
        CASE
            WHEN upper(right(LastName, 2)) IN ('II', 'JR', 'SR')
                THEN right(LastName, 2)
            WHEN upper(right(LastName, 3)) IN ('III')
                THEN right(LastName, 3)
            ELSE ''
        END                                               AS "Suffix",
        FirstInitial,
        Street,
        City,
        State,
        ZIP,
        left(Phone, 3)                                    AS "Area Code",
        Phone,
        TotalPurchases,
        TotalSpent
    FROM NormalizeCustomer
)
-- ETL Step 3 - Work with the cleaned data.
SELECT * FROM EnhanceCustomer;

SELECT * FROM course.EnhancedCustomer
ORDER BY LastName, FirstInitial, Street, City, State;

-- Here's a trick. DuckDB has no XML column type: keep the XML text in a VARCHAR column.
CREATE OR REPLACE TABLE course.XMLDemo AS
SELECT
    '<Customer>
         <LastName>Snedley</LastName>
         <FirstName>Mortimer</FirstName>
     </Customer>' AS "ImportLine";

SELECT * FROM course.XMLDemo;

-- Note: a single quote is the string delimiter, and a double quote is just a character in it.
-- Javascript doesn't care about its string delimiters but SQL does.
CREATE OR REPLACE TABLE course.JSONDemo AS
SELECT
    '{
        "customer":
        {
            "lastName": "Snedley",
            "firstName": "Clive"
        }
     }' AS "ImportLine";

SELECT * FROM course.JSONDemo;
