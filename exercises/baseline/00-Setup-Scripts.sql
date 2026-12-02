USE master;
GO

DROP DATABASE IF EXISTS CourseDB;
GO

CREATE DATABASE CourseDB;
GO

USE CourseDB;
GO

--345678901234567890123456789012345678901234567890123456789012345678901234567890

DROP TABLE IF EXISTS Customer;
GO

CREATE TABLE Customer
(
    LastName       VARCHAR(50),
    FirstName      VARCHAR(50),
    Street         VARCHAR(50),
    City           VARCHAR(50),
    State          VARCHAR(50),
    ZIP            VARCHAR(50),
    Phone          VARCHAR(50),
    TotalPurchases INT,
    TotalSpent     DECIMAL(12, 2)
);
GO

-- Test cases: Names reversed, invalid address for drawing, no ZIP code.
INSERT INTO Customer VALUES('Jim', 'Lehmer', '123 Main St', 'Raton', 'NM', NULL,
                            '575-555-2345', 5, 2315.14);
-- Test case: Two Jon/John Smiths (this and next one),
INSERT INTO Customer VALUES('Smith', 'Jon', '2345 Broadway Ave', 'New York',
                            'NY', '10024', '212-555-5648', 1, 149.95);
-- Test case: Non-numeric street number, no purchases.                            
INSERT INTO Customer VALUES('Smith', 'John', 'One Apple Park Way', 'Cupertino',
                            'CA', '95014', '(408) 555-9812', 0, 0);
-- Test case: No street number (still happens occasionally).                            
INSERT INTO Customer VALUES('Jones', 'Steve', 'Box 11, Rural Route HH',
                            'Podunk', 'MI', '48624', '906 555 3840', 2, 983.45);
-- Test cases: Father and son at same address, duplicate record for one of them.
-- "Lane" instead of "Ln". Shortened first name.
INSERT INTO Customer VALUES('McDunnough', 'Herb', '897 Sandy Lane', 'Tempe',
                            'AZ', '85281', '480-555-2094', 3, 765.87);
-- Suffix with punctuation, duplicate address. Duplicate phone with above.
INSERT INTO Customer VALUES('McDunnough, Jr.', 'Herbert', '897 Sandy Ln',
                            'Tempe', 'AZ', '85281', '(480) 555-2094', 1, 1092.34);
-- Suffix w/o punctuation, duplicate address.
INSERT INTO Customer VALUES('McDunnough Sr', 'Herbert', '897 Sandy Ln',
                            'Tempe', 'AZ', '85281', '480-555-2057', 7, 16343.25);
-- Duplicate address, missing purchases. No area code on phone.
INSERT INTO Customer VALUES('McDunnough', 'Edwina',  '897 Sandy Ln', 'Tempe',
                            'AZ', '85281', '555-2057', NULL, NULL);
-- Hyphenated last name, apostrophe in city.
INSERT INTO Customer VALUES('Smith-Jones', 'Jason', '4356 Blue St', 'O''Fallon',
                            'MO', '63366', '618-555-0148 use this # for Jane, too',
                            4, 3213.01);
-- Two last names, no hyphen. No apostrophe in city. Duplicate address, "Street"
-- instead of "St". Missing phone.
INSERT INTO Customer VALUES('Smith Jones', 'Jane', '4356 Blue Street', 'OFallon',
                            'MO', '63366', NULL, 1, 25.99);
GO

SELECT * FROM Customer ORDER BY 1, 2;
GO

DROP TABLE IF EXISTS MarketingList;
GO

CREATE TABLE MarketingList
(
    LastName       VARCHAR(50),
    FirstName      VARCHAR(50),
    Street         VARCHAR(50),
    City           VARCHAR(50),
    State          VARCHAR(50),
    ZIP            VARCHAR(50),
    Phone          VARCHAR(50)
)
GO

-- These were ran through some sort of marketing list cleanser/de-duper before we bought the list.
INSERT INTO MarketingList VALUES('Lehmer', 'James', '123 Main St', 'Raton', 'NM', 87740, '575-555-2345');
INSERT INTO MarketingList VALUES('Smith', 'Jon', '2345 Broadway Ave', 'New York', 'NY', '10024', '212-555-5648');
INSERT INTO MarketingList VALUES('Smith', 'John', '1 Apple Park Way', 'Cupertino', 'CA', '95014', '408-555-9812');
INSERT INTO MarketingList VALUES('Jones', 'Steven', 'Rural Route HH, Box 11', 'Podunk', 'MI', '48624', '906-555-3840');
INSERT INTO MarketingList VALUES('McDunnough, Jr.', 'Herbert', '897 Sandy Ln', 'Tempe', 'AZ', '85281', '480-555-2094');
INSERT INTO MarketingList VALUES('McDunnough, Sr.', 'Herbert', '897 Sandy Ln', 'Tempe', 'AZ', '85281', '480-555-2057');
INSERT INTO MarketingList VALUES('McDunnough', 'Edwina',  '897 Sandy Ln', 'Tempe', 'AZ', '85281', '480-555-2057');
INSERT INTO MarketingList VALUES('Smith-Jones', 'Jason', '4356 Blue St', 'O''Fallon', 'MO', '63366', '618-555-0148');
INSERT INTO MarketingList VALUES('Smith-Jones', 'Jane', '4356 Blue St', 'O''Fallon', 'MO', '63366', '618-555-2340');
GO

SELECT * FROM MarketingList;
GO

DROP TABLE IF EXISTS PostalAbbreviations;
GO

CREATE TABLE PostalAbbreviations
(
    StateOrProvince NVARCHAR(50) NOT NULL,
    FIPS INT NOT NULL,
    Abbreviation NVARCHAR(50) NOT NULL
);
GO

INSERT INTO PostalAbbreviations VALUES('Alabama', 1, 'AL');
INSERT INTO PostalAbbreviations VALUES('Alaska', 2, 'AK');
INSERT INTO PostalAbbreviations VALUES('Arizona', 4, 'AZ');
INSERT INTO PostalAbbreviations VALUES('Arkansas', 5, 'AR');
INSERT INTO PostalAbbreviations VALUES('California', 6, 'CA');
INSERT INTO PostalAbbreviations VALUES('Colorado', 8, 'CO');
INSERT INTO PostalAbbreviations VALUES('Connecticut', 9, 'CT');
INSERT INTO PostalAbbreviations VALUES('Delaware', 10, 'DE');
INSERT INTO PostalAbbreviations VALUES('District of Columbia', 11, 'DC');
INSERT INTO PostalAbbreviations VALUES('Florida', 12, 'FL');
INSERT INTO PostalAbbreviations VALUES('Georgia', 13, 'GA');
INSERT INTO PostalAbbreviations VALUES('Hawaii', 15, 'HI');
INSERT INTO PostalAbbreviations VALUES('Idaho', 16, 'ID');
INSERT INTO PostalAbbreviations VALUES('Illinois', 17, 'IL');
INSERT INTO PostalAbbreviations VALUES('Indiana', 18, 'IN');
INSERT INTO PostalAbbreviations VALUES('Iowa', 19, 'IA');
INSERT INTO PostalAbbreviations VALUES('Kansas', 20, 'KS');
INSERT INTO PostalAbbreviations VALUES('Kentucky', 21, 'KY');
INSERT INTO PostalAbbreviations VALUES('Louisiana', 22, 'LA');
INSERT INTO PostalAbbreviations VALUES('Maine', 23, 'ME');
INSERT INTO PostalAbbreviations VALUES('Maryland', 24, 'MD');
INSERT INTO PostalAbbreviations VALUES('Massachusetts', 25, 'MA');
INSERT INTO PostalAbbreviations VALUES('Michigan', 26, 'MI');
INSERT INTO PostalAbbreviations VALUES('Minnesota', 27, 'MN');
INSERT INTO PostalAbbreviations VALUES('Mississippi', 28, 'MS');
INSERT INTO PostalAbbreviations VALUES('Missouri', 29, 'MO');
INSERT INTO PostalAbbreviations VALUES('Montana', 30, 'MT');
INSERT INTO PostalAbbreviations VALUES('Nebraska', 31, 'NE');
INSERT INTO PostalAbbreviations VALUES('Nevada', 32, 'NV');
INSERT INTO PostalAbbreviations VALUES('New Hampshire', 33, 'NH');
INSERT INTO PostalAbbreviations VALUES('New Jersey', 34, 'NJ');
INSERT INTO PostalAbbreviations VALUES('New Mexico', 35, 'NM');
INSERT INTO PostalAbbreviations VALUES('New York', 36, 'NY');
INSERT INTO PostalAbbreviations VALUES('North Carolina', 37, 'NC');
INSERT INTO PostalAbbreviations VALUES('North Dakota', 38, 'ND');
INSERT INTO PostalAbbreviations VALUES('Ohio', 39, 'OH');
INSERT INTO PostalAbbreviations VALUES('Oklahoma', 40, 'OK');
INSERT INTO PostalAbbreviations VALUES('Oregon', 41, 'OR');
INSERT INTO PostalAbbreviations VALUES('Pennsylvania', 42, 'PA');
INSERT INTO PostalAbbreviations VALUES('Rhode Island', 44, 'RI');
INSERT INTO PostalAbbreviations VALUES('South Carolina', 45, 'SC');
INSERT INTO PostalAbbreviations VALUES('South Dakota', 46, 'SD');
INSERT INTO PostalAbbreviations VALUES('Tennessee', 47, 'TN');
INSERT INTO PostalAbbreviations VALUES('Texas', 48, 'TX');
INSERT INTO PostalAbbreviations VALUES('Utah', 49, 'UT');
INSERT INTO PostalAbbreviations VALUES('Vermont', 50, 'VT');
INSERT INTO PostalAbbreviations VALUES('Virginia', 51, 'VA');
INSERT INTO PostalAbbreviations VALUES('Washington', 53, 'WA');
INSERT INTO PostalAbbreviations VALUES('West Virginia', 54, 'WV');
INSERT INTO PostalAbbreviations VALUES('Wisconsin', 55, 'WI');
INSERT INTO PostalAbbreviations VALUES('Wyoming', 56, 'WY');
GO

SELECT * FROM PostalAbbreviations ORDER BY StateOrProvince;
GO

DROP VIEW IF EXISTS EnhancedCustomer;
GO

CREATE VIEW EnhancedCustomer
AS
WITH NormalizeCustomer
AS
(
    SELECT
        REPLACE(TRANSLATE(LastName, '''-.,', '    '), ' ', '')      [LastName],
        LEFT(FirstName, 1)                                          [FirstInitial],
        LEFT(REPLACE(TRANSLATE(Street, '.,-', '   '), ' ', ''), 10) [Street],
        REPLACE(TRANSLATE(City, '''-.,', '    '), ' ', '')          [City],
        ISNULL(State, '')                                           [State],     -- Users hate NULLs        
        ISNULL(ZIP, '')                                             [ZIP],
        CASE
            WHEN Phone IS NULL THEN ''
            WHEN LEN(Phone) < 10 THEN ''
            ELSE LEFT(REPLACE(TRANSLATE(Phone, '()-', '   '), ' ', ''), 10)
        END                                                         [Phone],
        ISNULL(TotalPurchases, 0)                                   [TotalPurchases],
        COALESCE(TotalSpent, 0.0)                                   [TotalSpent] -- Just a different way
    FROM Customer
),
-- ETL Step 2 - Enhance the data by pulling out elements for separate consideration.
EnhanceCustomer
AS
(
    SELECT
        CASE
            WHEN RIGHT(LastName, 2) IN ('II', 'JR', 'SR')
                THEN LEFT(LastName, LEN(LastName) - 2)
            WHEN RIGHT(LastName, 3) IN ('III')
                THEN LEFT(LastName, LEN(LastName) - 3)
            ELSE LastName
        END                                               [LastName],
        CASE
            WHEN RIGHT(LastName, 2) IN ('II', 'JR', 'SR')
                THEN RIGHT(LastName, 2)
            WHEN RIGHT(LastName, 3) IN ('III')
                THEN RIGHT(LastName, 3)
            ELSE ''
        END                                               [Suffix],
        FirstInitial,
        Street,
        City,
        State,
        ZIP,
        LEFT(Phone, 3)                                    [Area Code],
        Phone,
        TotalPurchases,
        TotalSpent
FROM NormalizeCustomer
)
-- ETL Step 3 - Work with the cleaned data.
SELECT * FROM EnhanceCustomer;
GO

SELECT * FROM EnhancedCustomer
ORDER BY LastName, FirstInitial, Street, City, State;
GO

DROP TABLE IF EXISTS XMLDemo;
GO

-- Here's a trick.
SELECT 
    CAST(
         '<Customer>
             <LastName>Snedley</LastName>
             <FirstName>Mortimer</FirstName>
         </Customer>'
         AS XML)                             [ImportLine]
INTO XMLDemo;
GO

SELECT * FROM XMLDemo;
GO

DROP TABLE IF EXISTS JSONDemo;
GO

-- Note the embedded double quotes within the single quoted string,
-- 'cause Javascript don't care about its string delimiters but SQL does.
SELECT
    CAST(
         '{
            "customer":
            {
                "lastName": "Snedley",
                "firstName": "Clive"
            }
           }'
    AS VARCHAR(MAX))                          [ImportLine]
INTO JSONDemo;
GO

SELECT * FROM JSONDemo;
GO