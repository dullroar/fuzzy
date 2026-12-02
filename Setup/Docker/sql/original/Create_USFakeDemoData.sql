DROP TABLE IF EXISTS dbo.USFakeDemoData;
CREATE TABLE dbo.USFakeDemoData
(
    last_name nvarchar(50) NULL,
    first_name nvarchar(50) NULL,
    company_name nvarchar(50) NULL,
    address nvarchar(50) NULL,
    city nvarchar(50) NULL,
    county nvarchar(50) NULL,
    state nvarchar(50) NULL,
    zip int NULL,
    phone1 nvarchar(50) NULL,
    phone2 nvarchar(50) NULL,
    email nvarchar(50) NULL,
    web nvarchar(50) NULL
);
