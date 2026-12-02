-- Run me when: you want to check your answer to the capstone lab. Run the setup first
-- (sql/setup/01-tables.sql and 02-views.sql, from the repository root). This file loads the list itself.
-- This is one reference solution. Your weights can differ. What counts is that you can defend each one.

-- Load the list. Every column is text, so the leading zeros of a ZIP code and the plus sign of a phone survive.
CREATE SCHEMA IF NOT EXISTS course;
CREATE OR REPLACE TABLE course.CapstoneIncoming AS
SELECT *
FROM read_csv(
    'data/capstone/incoming.csv',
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

-- SOLUTION: the cleaning, one macro for each kind of dirt.
-- Text: no-break space becomes a space, accents go, case goes, and every character that is not a letter,
-- a digit or a space goes. That removes the zero-width space, the commas and the periods. A run of spaces
-- becomes one space.
CREATE OR REPLACE MACRO course.clean_text(x) AS
    trim(regexp_replace(regexp_replace(lower(strip_accents(replace(x, chr(160), ' '))), '[^a-z0-9 ]', '', 'g'), ' +', ' ', 'g'));

-- A last name also loses a suffix (Jr, Sr, II, III, IV).
CREATE OR REPLACE MACRO course.last_key(x) AS
    regexp_replace(course.clean_text(x), ' (jr|sr|ii|iii|iv)$', '');

-- A street: the long words become the short words of the master (Street to St, North to N).
CREATE OR REPLACE MACRO course.street_key(x) AS
    array_to_string(
        list_transform(
            string_split(course.clean_text(x), ' '),
            lambda w: coalesce(
                map_extract(MAP {'street': 'st', 'avenue': 'ave', 'road': 'rd', 'drive': 'dr', 'lane': 'ln',
                                 'trail': 'trl', 'north': 'n', 'south': 's', 'east': 'e', 'west': 'w'}, w)[1],
                w)),
        ' ');

-- A ZIP code: the first five digits, so a ZIP+4 is the same as the ZIP.
CREATE OR REPLACE MACRO course.zip_key(x) AS left(regexp_replace(x, '[^0-9]', '', 'g'), 5);

-- A phone: the last ten digits, so +1 and the brackets do not matter. An empty phone is NULL.
CREATE OR REPLACE MACRO course.phone_key(x) AS nullif(right(regexp_replace(x, '[^0-9]', '', 'g'), 10), '');

-- An email: no spaces, no invisible characters, lower case.
CREATE OR REPLACE MACRO course.email_key(x) AS nullif(lower(regexp_replace(x, '[^A-Za-z0-9@._+-]', '', 'g')), '');

-- The name points for one reading of the names. The last name is worth the most (30): it is the part
-- that a person writes the same way each time. The first name is worth 15 when it is the same. A
-- nickname (Jim for James) or a short form (Geoff for Geoffrey) has the same first letter, so it is
-- worth half (8). A different first letter gives 0. A first name in the list can be empty: it gives 0.
CREATE OR REPLACE MACRO course.name_points(ifirst, ilast, cfirst, clast) AS
    (CASE WHEN course.last_key(ilast) = course.last_key(clast) AND course.last_key(clast) <> '' THEN 30 ELSE 0 END)
    + (CASE WHEN course.clean_text(ifirst) = course.clean_text(cfirst) AND course.clean_text(cfirst) <> '' THEN 15
            WHEN left(course.clean_text(ifirst), 1) = left(course.clean_text(cfirst), 1)
                 AND course.clean_text(cfirst) <> '' THEN 8
            ELSE 0 END);

-- SOLUTION: the scoring. Every incoming row meets every customer (41 rows by 508 rows is small), and
-- each pair gets one score from 0 to 100:
--   name     up to 45  (the better of the straight reading and the swapped reading, so a swapped name is found)
--   street   20        the street has the same number and the same words after cleaning
--   ZIP      10        the same five digits
--   phone    15        any phone of the list equals any phone of the customer (a list can have only the second one)
--   email    10        the same address after cleaning
-- The street (20) is worth more than the ZIP (10): a street with its number tells a home apart, and a ZIP
-- code covers a whole area. A phone (15) is worth more than an email (10) because the list shows more
-- phone numbers than emails, and a household can share a phone but rarely shares an email. We leave out
-- the city and the state: the ZIP gives the same fact, and the city has spelling variants (San Jose, San José).
-- The best pair of each incoming row is kept. A tie goes to the lowest customer id.
CREATE OR REPLACE TABLE course.CapstoneScore AS
WITH Pair AS
(
    SELECT
        I.incoming_id,
        C.id AS customer_id,
        greatest(
            course.name_points(I.first_name, I.last_name, C.first_name, C.last_name),
            course.name_points(I.last_name, I.first_name, C.first_name, C.last_name)
        ) AS name_score,
        CASE WHEN course.street_key(I.address) = course.street_key(C.address) THEN 20 ELSE 0 END AS street_score,
        CASE WHEN course.zip_key(I.zip) = course.zip_key(C.zip) THEN 10 ELSE 0 END AS zip_score,
        CASE WHEN course.phone_key(I.phone1) IN (course.phone_key(C.phone1), course.phone_key(C.phone2))
              OR course.phone_key(I.phone2) IN (course.phone_key(C.phone1), course.phone_key(C.phone2))
             THEN 15 ELSE 0 END AS phone_score,
        CASE WHEN course.email_key(I.email) = course.email_key(C.email) THEN 10 ELSE 0 END AS email_score
    FROM course.CapstoneIncoming I
    CROSS JOIN crm.Customer C
)
SELECT
    incoming_id,
    customer_id,
    name_score + street_score + zip_score + phone_score + email_score AS score,
    name_score, street_score, zip_score, phone_score, email_score
FROM Pair
QUALIFY row_number() OVER (
    PARTITION BY incoming_id
    ORDER BY name_score + street_score + zip_score + phone_score + email_score DESC, customer_id
) = 1;

-- SOLUTION: the threshold. The scores of the true matches are all 85 or more: even a nickname with a
-- dirty street gives at least 93, because the other four facts agree. The look-alike rows are at 83 or less.
-- They share the address and the phone with a customer, and they share the last name, but the first name
-- and the email are not the same. A threshold of 85 sits in the empty space between the two groups. A row
-- that matches nobody gets 40 or less. A lower threshold finds the same matches and lets a look-alike in.
-- CHECK: The result has the columns incoming_id, customer_id and score, one row for each match, and
-- no score below 85.
SELECT incoming_id, customer_id, score
FROM course.CapstoneScore
WHERE score >= 85
ORDER BY incoming_id;
