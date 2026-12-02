DROP TABLE IF EXISTS dbo.PotentialMatches;
SELECT
    first_name,
    last_name,
    company_name,
    address,
    city,
    county,
    state,
    zip,
    country,
    phone1,
    phone2,
    email,
    web_address
INTO dbo.PotentialMatches
FROM crm.Customer
WHERE
        last_name LIKE 'Snedley%'
   OR last_name = 'O''Connor'
   OR last_name = 'Garcia Lopez'
   OR company_name LIKE '%Snedley%'
   OR company_name IS NOT NULL
;
WITH PartitionedCustomers
         AS
         (
             SELECT
                 first_name,
                 last_name,
                 company_name,
                 address,
                 city,
                 county,
                 state,
                 zip,
                 country,
                 phone1,
                 phone2,
                 email,
                 web_address,
                 ROW_NUMBER() OVER(ORDER BY last_name) RowNum
             FROM crm.Customer
--              FROM TestDb.crm.Customer
             WHERE
                 last_name IS NOT NULL
               AND last_name NOT LIKE 'Snedley%'
         )
INSERT INTO dbo.PotentialMatches
SELECT
    first_name,
    last_name,
    company_name,
    address,
    city,
    county,
    state,
    zip,
    country,
    phone1,
    phone2,
    email,
    web_address
FROM PartitionedCustomers
WHERE
    RowNum % 25 = 0 -- Tunable # of rows to extract
;
INSERT INTO dbo.PotentialMatches
SELECT
    first_name,
    last_name,
    company_name,
    address,
    city,
    county,
    state,
    zip,
    country,
    phone1,
    phone2,
    email,
    web_address
FROM crm.Customer
WHERE
        last_name = 'O''Connor';
-- Mess things up a bit, just like in real incoming data.
UPDATE dbo.PotentialMatches SET first_name = 'Gerald' WHERE first_name = 'Jerry';
UPDATE dbo.PotentialMatches SET first_name = 'Roz' WHERE first_name = 'Roslyn';
UPDATE dbo.PotentialMatches SET first_name = 'G.' WHERE first_name = 'Gary';
UPDATE dbo.PotentialMatches SET last_name = 'Degroot-Smith' WHERE last_name = 'Degroot';
UPDATE dbo.PotentialMatches SET phone1 = RIGHT(phone1, 8) WHERE LEFT(phone1, 3) IN ('323', '707');
UPDATE dbo.PotentialMatches SET phone2 = RIGHT(phone2, 8) WHERE LEFT(phone2, 3) IN ('323', '707', '410');
UPDATE dbo.PotentialMatches SET city = 'L.A.' WHERE city = 'Los Angeles';
UPDATE dbo.PotentialMatches SET city = 'St. Martins' WHERE city = 'Jefferson City';
UPDATE dbo.PotentialMatches SET zip = NULL WHERE zip IN ('07306', '90006', '21061');
UPDATE dbo.PotentialMatches SET state = NULL WHERE zip IN ('95054');
UPDATE dbo.PotentialMatches SET email = 'dkines@examplecom' WHERE email = 'dkines@example.com';
UPDATE dbo.PotentialMatches SET company_name = 'Husser Associates' WHERE last_name = 'Husser';
UPDATE dbo.PotentialMatches SET address = REPLACE(address, ' Rd', ' Road');
INSERT INTO dbo.PotentialMatches VALUES
    (
        'Mortimer',
        'Snedley, Jr.',
        NULL,
        '443 Arroyo',
        'Raton',
        NULL,
        'NM',
        '87740',
        NULL,
        '575-555-0957',
        '575-555-0956',
        'mortimer.snedley.jr@example.com',
        NULL
    );
INSERT INTO dbo.PotentialMatches VALUES
    (
        'Mortimer',
        'Snedley, Jr.',
        'Snedley and Sons LLC',
        '443 Arroyo RD',
        'Raton',
        NULL,
        'NM',
        '87740',
        'United States',
        '575-555-0957',
        '575-555-0956',
        'mortimer.snedley.jr@snedley.test',
        'www.snedley.test');
INSERT INTO dbo.PotentialMatches VALUES
    (
        'Clive',
        'Snedley',
        'Pining Fjordlands Homeward, L.L.C.',
        '945 Benedict Arnold Ln',
        'Renous',
        'Northumberland',
        'NB',
        'E9E 0B6',
        'Canada',
        '200-555-6438',
        '200-555-9236',
        'clive.snedley@example.com',
        NULL
    );
-- The following sets ZIP+4 in a crude but effective way.
UPDATE dbo.PotentialMatches
SET zip = concat(zip , '-' , RIGHT(COALESCE(phone1, phone2, '0000'), 4));
SELECT COUNT(*) as "# of Incoming Records" FROM dbo.PotentialMatches;
-- We now have updated everything enough we have zero matches. Good!
-- This is what we will be working on.
SELECT COUNT(*) as "# Absolute Matches"
FROM crm.NormalizedCustomer C
    INNER JOIN dbo.PotentialMatches P ON
    COALESCE(C.FirstName, '') = COALESCE(P.first_name, '')
    AND COALESCE(C.LastName, '') = COALESCE(P.last_name, '')
    AND COALESCE(C.Company, '') = COALESCE(P.company_name, '')
    AND COALESCE(C.PostalCode, '') = COALESCE(P.zip, '')
    AND COALESCE(C.MobilePhone, '') = COALESCE(P.phone1, '')
    AND COALESCE(C.HomePhone, '') = COALESCE(P.phone2, '')
    AND COALESCE(C.Email, '') = COALESCE(P.email, '')
    AND COALESCE(C.Web, '') = COALESCE(P.web_address, '');
SELECT * FROM dbo.PotentialMatches ORDER BY last_name, first_name;
