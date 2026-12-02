-- Run me when: you want to see the CREATE statements that Course/17-Code-SQL-Generating-SQL.sql writes.
-- Run Course/00-Setup-Scripts.sql first (from the repository root). This is the output of the second
-- query in file 17. It makes a copy of each table in a schema named backup.
-- Original defect fixed: the SQL Server output had DECIMAL(2, 12), the scale and precision swapped.
-- DuckDB gives the right type, DECIMAL(12,2).
CREATE SCHEMA IF NOT EXISTS backup;
CREATE OR REPLACE TABLE backup.Customer ("LastName" VARCHAR, "FirstName" VARCHAR, "Street" VARCHAR, "City" VARCHAR, "State" VARCHAR, "ZIP" VARCHAR, "Phone" VARCHAR, "TotalPurchases" INTEGER, "TotalSpent" DECIMAL(12,2));
CREATE OR REPLACE TABLE backup.JSONDemo ("ImportLine" VARCHAR);
CREATE OR REPLACE TABLE backup.MarketingList ("LastName" VARCHAR, "FirstName" VARCHAR, "Street" VARCHAR, "City" VARCHAR, "State" VARCHAR, "ZIP" VARCHAR, "Phone" VARCHAR);
CREATE OR REPLACE TABLE backup.XMLDemo ("ImportLine" VARCHAR);
