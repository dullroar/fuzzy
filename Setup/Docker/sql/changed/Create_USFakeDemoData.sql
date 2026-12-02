DROP SCHEMA IF EXISTS dbo;
CREATE SCHEMA dbo;

DROP TABLE IF EXISTS dbo.USFakeDemoData;

CREATE TABLE dbo.USFakeDemoData
(
    last_name varchar(50) NULL,
    first_name varchar(50) NULL,
    company_name varchar(50) NULL,
    address varchar(50) NULL,
    city varchar(50) NULL,
    county varchar(50) NULL,
    state varchar(50) NULL,
    zip int NULL,
    phone1 varchar(50) NULL,
    phone2 varchar(50) NULL,
    email varchar(50) NULL,
    web varchar(50) NULL
);
