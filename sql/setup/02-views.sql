-- Derived views shared by the numbered notebooks.
--
-- Run me when: after sql/setup/01-tables.sql.
--
-- A view is not a file. Its rows come from the tables, so an edit to a CSV changes the view
-- when you reload the tables.

-- Renamed columns, and phone numbers without '-', '(', ')' and spaces.
CREATE OR REPLACE VIEW crm.NormalizedCustomer AS
SELECT
    last_name AS LastName,
    first_name AS FirstName,
    company_name AS Company,
    address AS Address1,
    city AS City,
    county AS County,
    state AS State,
    zip AS PostalCode,
    country,
    replace(translate(phone1, '-()', '   '), ' ', '') AS MobilePhone,
    replace(translate(phone2, '-()', '   '), ' ', '') AS HomePhone,
    email AS Email,
    web_address AS Web
FROM crm.Customer;

-- One row for each state code, including the codes with no customers (Total = 0).
-- A customer with no state has its own row with a NULL State.
CREATE OR REPLACE VIEW crm.CustomerCountByState AS
SELECT State, Total
FROM
(
    SELECT State, count(*) AS Total
    FROM crm.NormalizedCustomer
    GROUP BY State
) AS A
UNION
SELECT A.Abbreviation AS State, 0 AS Total
FROM ref.PostalAbbreviations AS A
LEFT OUTER JOIN crm.NormalizedCustomer AS C
    ON A.Abbreviation = C.State
WHERE C.State IS NULL;
