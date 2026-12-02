DROP VIEW IF EXISTS crm.CustomerCountByState;
DROP VIEW IF EXISTS crm.NormalizedCustomer;
DROP TABLE IF EXISTS crm.Customer;
DROP SCHEMA IF EXISTS crm;

DROP TABLE IF EXISTS ref.PostalAbbreviations;
DROP SCHEMA IF EXISTS ref;

DROP TABLE IF EXISTS staging.Customers;
DROP TABLE IF EXISTS staging.Dedup;
DROP TABLE IF EXISTS staging.FilteredCustomers;
DROP TABLE IF EXISTS staging.ImportCustomer;
DROP TABLE if EXISTS staging.InterestingAreaCodes;
DROP SCHEMA IF EXISTS staging;

CREATE SCHEMA crm;

CREATE SCHEMA ref;

CREATE SCHEMA staging;

CREATE TABLE crm.Customer
(
    id INT GENERATED ALWAYS AS IDENTITY NOT NULL PRIMARY KEY,
	first_name VARCHAR(50) NULL,
	last_name VARCHAR(50) NULL,
	company_name VARCHAR(50) NULL,
	address VARCHAR(50) NULL,
	city VARCHAR(50) NULL,
	county VARCHAR(50) NULL,
	state VARCHAR(50) NULL,
	zip VARCHAR(50) NULL,
	country VARCHAR(50) DEFAULT('USA') NULL,
	phone1 VARCHAR(50) NULL,
	phone2 VARCHAR(50) NULL,
	email VARCHAR(50) NULL,
	web_address VARCHAR(50) NULL
);

CREATE TABLE ref.PostalAbbreviations
(
    StateOrProvince VARCHAR(50) NOT NULL,
    FIPS INT NOT NULL,
    Abbreviation VARCHAR(50) NOT NULL
);

INSERT INTO ref.PostalAbbreviations VALUES('Alabama', 1, 'AL');
INSERT INTO ref.PostalAbbreviations VALUES('Alaska', 2, 'AK');
INSERT INTO ref.PostalAbbreviations VALUES('Arizona', 4, 'AZ');
INSERT INTO ref.PostalAbbreviations VALUES('Arkansas', 5, 'AR');
INSERT INTO ref.PostalAbbreviations VALUES('California', 6, 'CA');
INSERT INTO ref.PostalAbbreviations VALUES('Colorado', 8, 'CO');
INSERT INTO ref.PostalAbbreviations VALUES('Connecticut', 9, 'CT');
INSERT INTO ref.PostalAbbreviations VALUES('Delaware', 10, 'DE');
INSERT INTO ref.PostalAbbreviations VALUES('District of Columbia', 11, 'DC');
INSERT INTO ref.PostalAbbreviations VALUES('Florida', 12, 'FL');
INSERT INTO ref.PostalAbbreviations VALUES('Georgia', 13, 'GA');
INSERT INTO ref.PostalAbbreviations VALUES('Hawaii', 15, 'HI');
INSERT INTO ref.PostalAbbreviations VALUES('Idaho', 16, 'ID');
INSERT INTO ref.PostalAbbreviations VALUES('Illinois', 17, 'IL');
INSERT INTO ref.PostalAbbreviations VALUES('Indiana', 18, 'IN');
INSERT INTO ref.PostalAbbreviations VALUES('Iowa', 19, 'IA');
INSERT INTO ref.PostalAbbreviations VALUES('Kansas', 20, 'KS');
INSERT INTO ref.PostalAbbreviations VALUES('Kentucky', 21, 'KY');
INSERT INTO ref.PostalAbbreviations VALUES('Louisiana', 22, 'LA');
INSERT INTO ref.PostalAbbreviations VALUES('Maine', 23, 'ME');
INSERT INTO ref.PostalAbbreviations VALUES('Maryland', 24, 'MD');
INSERT INTO ref.PostalAbbreviations VALUES('Massachusetts', 25, 'MA');
INSERT INTO ref.PostalAbbreviations VALUES('Michigan', 26, 'MI');
INSERT INTO ref.PostalAbbreviations VALUES('Minnesota', 27, 'MN');
INSERT INTO ref.PostalAbbreviations VALUES('Mississippi', 28, 'MS');
INSERT INTO ref.PostalAbbreviations VALUES('Missouri', 29, 'MO');
INSERT INTO ref.PostalAbbreviations VALUES('Montana', 30, 'MT');
INSERT INTO ref.PostalAbbreviations VALUES('Nebraska', 31, 'NE');
INSERT INTO ref.PostalAbbreviations VALUES('Nevada', 32, 'NV');
INSERT INTO ref.PostalAbbreviations VALUES('New Hampshire', 33, 'NH');
INSERT INTO ref.PostalAbbreviations VALUES('New Jersey', 34, 'NJ');
INSERT INTO ref.PostalAbbreviations VALUES('New Mexico', 35, 'NM');
INSERT INTO ref.PostalAbbreviations VALUES('New York', 36, 'NY');
INSERT INTO ref.PostalAbbreviations VALUES('North Carolina', 37, 'NC');
INSERT INTO ref.PostalAbbreviations VALUES('North Dakota', 38, 'ND');
INSERT INTO ref.PostalAbbreviations VALUES('Ohio', 39, 'OH');
INSERT INTO ref.PostalAbbreviations VALUES('Oklahoma', 40, 'OK');
INSERT INTO ref.PostalAbbreviations VALUES('Oregon', 41, 'OR');
INSERT INTO ref.PostalAbbreviations VALUES('Pennsylvania', 42, 'PA');
INSERT INTO ref.PostalAbbreviations VALUES('Rhode Island', 44, 'RI');
INSERT INTO ref.PostalAbbreviations VALUES('South Carolina', 45, 'SC');
INSERT INTO ref.PostalAbbreviations VALUES('South Dakota', 46, 'SD');
INSERT INTO ref.PostalAbbreviations VALUES('Tennessee', 47, 'TN');
INSERT INTO ref.PostalAbbreviations VALUES('Texas', 48, 'TX');
INSERT INTO ref.PostalAbbreviations VALUES('Utah', 49, 'UT');
INSERT INTO ref.PostalAbbreviations VALUES('Vermont', 50, 'VT');
INSERT INTO ref.PostalAbbreviations VALUES('Virginia', 51, 'VA');
INSERT INTO ref.PostalAbbreviations VALUES('Washington', 53, 'WA');
INSERT INTO ref.PostalAbbreviations VALUES('West Virginia', 54, 'WV');
INSERT INTO ref.PostalAbbreviations VALUES('Wisconsin', 55, 'WI');
INSERT INTO ref.PostalAbbreviations VALUES('Wyoming', 56, 'WY');

INSERT INTO crm.Customer
(first_name, last_name, company_name, address, city, county,
 state, zip, country, phone1, phone2, email, web_address)
SELECT
    first_name,
    last_name,
    company_name,
    address,
    city,
    county,
    state,
    /*
       We will discuss RIGHT in the chapter on SQL functions.
       And BTW, there are other ways to do this.
    */
    RIGHT(CONCAT('00000', CAST(zip AS VARCHAR)),5),
    CASE ROW_NUMBER() OVER(ORDER BY last_name, first_name) % 5
        WHEN 0 THEN 'USA'
        WHEN 1 THEN 'U.S.A.'
        WHEN 2 THEN 'US'
        WHEN 3 THEN 'U.S.'
        ELSE 'United States'
    END,
    phone1,
    phone2,
    email,
    web
FROM dbo.USFakeDemoData
ORDER BY last_name, first_name;

CREATE VIEW crm.NormalizedCustomer
AS
(
    SELECT
        last_name LastName,
        first_name FirstName,
        company_name Company,
        address Address1,
        city City,
        county County,
        state State,
        zip PostalCode,
        country,
        /*
           We will discuss REPLACE and TRANSLATE in the chapter
           on SQL functions.
        */
        REPLACE(TRANSLATE(phone1, '-()', '   '), ' ', '') MobilePhone,
        REPLACE(TRANSLATE(phone2, '-()', '   '), ' ', '') HomePhone,
        email Email,
        web_address Web
    FROM crm.Customer
);

CREATE VIEW crm.CustomerCountByState
AS
(
    SELECT
        State,
        Total
    FROM
    (
        SELECT
            State,
            COUNT(*) Total
        FROM crm.NormalizedCustomer
        GROUP BY State
    ) A
    UNION
    SELECT
        A.Abbreviation State,
        0 Total
    FROM ref.PostalAbbreviations A
    LEFT OUTER JOIN crm.NormalizedCustomer C ON
        A.Abbreviation = C.State
    WHERE
        C.State IS NULL
);

