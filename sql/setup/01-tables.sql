-- Load the teaching CSVs into DuckDB tables.
--
-- Run me when: you start a session, or after you edit a file in data/.
--
-- Run from the repository root. Paths are relative to that directory.
-- To read the CSVs from another folder, set the variable first:
--     SET VARIABLE data_dir = 'path/to/folder';
--
-- The script is safe to run again: CREATE OR REPLACE rebuilds each table from the CSV.
-- Every identifier, ZIP code and phone number is text, so leading zeros survive.
-- An empty CSV field is NULL (data/README.md). import_customers.csv spells NULL as NULL.

CREATE SCHEMA IF NOT EXISTS crm;
CREATE SCHEMA IF NOT EXISTS ref;
CREATE SCHEMA IF NOT EXISTS dbo;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS course;

-- The customer master. id replaces the SQL Server identity column.
CREATE OR REPLACE TABLE crm.Customer AS
SELECT *
FROM read_csv(
    coalesce(getvariable('data_dir'), 'data') || '/customers.csv',
    header = true,
    columns = {
        'id': 'INTEGER',
        'first_name': 'VARCHAR',
        'last_name': 'VARCHAR',
        'company_name': 'VARCHAR',
        'address': 'VARCHAR',
        'city': 'VARCHAR',
        'county': 'VARCHAR',
        'state': 'VARCHAR',
        'zip': 'VARCHAR',
        'country': 'VARCHAR',
        'phone1': 'VARCHAR',
        'phone2': 'VARCHAR',
        'email': 'VARCHAR',
        'web_address': 'VARCHAR'
    }
);

-- The incoming list. incoming_id links to nothing in the master: finding the match is the task.
CREATE OR REPLACE TABLE dbo.PotentialMatches AS
SELECT *
FROM read_csv(
    coalesce(getvariable('data_dir'), 'data') || '/incoming_customers.csv',
    header = true,
    columns = {
        'incoming_id': 'INTEGER',
        'first_name': 'VARCHAR',
        'last_name': 'VARCHAR',
        'company_name': 'VARCHAR',
        'address': 'VARCHAR',
        'city': 'VARCHAR',
        'county': 'VARCHAR',
        'state': 'VARCHAR',
        'zip': 'VARCHAR',
        'country': 'VARCHAR',
        'phone1': 'VARCHAR',
        'phone2': 'VARCHAR',
        'email': 'VARCHAR',
        'web_address': 'VARCHAR'
    }
);

-- State names, FIPS codes and postal codes.
CREATE OR REPLACE TABLE ref.PostalAbbreviations AS
SELECT *
FROM read_csv(
    coalesce(getvariable('data_dir'), 'data') || '/postal_abbreviations.csv',
    header = true,
    columns = {
        'StateOrProvince': 'VARCHAR',
        'FIPS': 'INTEGER',
        'Abbreviation': 'VARCHAR'
    }
);

-- The import file as the import wizard shows it. Its NULL is the four letters NULL.
CREATE OR REPLACE TABLE staging.ImportCustomer AS
SELECT *
FROM read_csv(
    coalesce(getvariable('data_dir'), 'data') || '/import_customers.csv',
    header = true,
    nullstr = 'NULL',
    columns = {
        'LastName': 'VARCHAR',
        'FirstName': 'VARCHAR',
        'Address1': 'VARCHAR',
        'PostalCode': 'VARCHAR',
        'MobilePhone': 'VARCHAR'
    }
);

-- Course lab tables.
CREATE OR REPLACE TABLE course.Customer AS
SELECT *
FROM read_csv(
    coalesce(getvariable('data_dir'), 'data') || '/course_customers.csv',
    header = true,
    columns = {
        'LastName': 'VARCHAR',
        'FirstName': 'VARCHAR',
        'Street': 'VARCHAR',
        'City': 'VARCHAR',
        'State': 'VARCHAR',
        'ZIP': 'VARCHAR',
        'Phone': 'VARCHAR',
        'TotalPurchases': 'INTEGER',
        'TotalSpent': 'DECIMAL(12, 2)'
    }
);

CREATE OR REPLACE TABLE course.MarketingList AS
SELECT *
FROM read_csv(
    coalesce(getvariable('data_dir'), 'data') || '/course_marketing_list.csv',
    header = true,
    columns = {
        'LastName': 'VARCHAR',
        'FirstName': 'VARCHAR',
        'Street': 'VARCHAR',
        'City': 'VARCHAR',
        'State': 'VARCHAR',
        'ZIP': 'VARCHAR',
        'Phone': 'VARCHAR'
    }
);
