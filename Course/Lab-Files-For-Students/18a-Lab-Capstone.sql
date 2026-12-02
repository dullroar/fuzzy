-- Run me when: you do the capstone lab. Run the setup first (sql/setup/01-tables.sql and
-- 02-views.sql, from the repository root). Write your answers below the exercise, and run them in DuckDB.
--
-- The story: a partner company sends you a list of people. Some of them are already in crm.Customer.
-- Some are not. A few look like a customer but are another person. The list is dirty, as lists are.
-- Your job: find the customers in the list, and do not find anybody else.
-- Use what the earlier chapters teach: clean each column, score each pair of rows, choose a threshold. The answer is not one query. It is a set of choices, and you must defend them.

-- Step 1. Load the list. This statement is the same for everybody.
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

-- Step 2. Look at the list. Read all of it. Do not trust what you see: some text has characters that
-- you cannot see. Write down each kind of dirt that you find, and the chapter that teaches its cure.
SELECT * FROM course.CapstoneIncoming ORDER BY incoming_id;

-- Step 3. Try the easy way first. How many people does an exact match on first name and last name find?
-- (Do not tune it. The point is to see how far it falls short.)
SELECT count(*) AS "ExactNameMatches"
FROM course.CapstoneIncoming I
INNER JOIN crm.Customer C ON I.first_name = C.first_name AND I.last_name = C.last_name;

-- EXERCISE 1:
-- Write a scoring query. It must:
--   a. clean each column that you use (case, accents, punctuation, invisible characters, street words,
--      ZIP+4, phone format, email spaces),
--   b. give each pair of an incoming row and a customer a score that is the sum of weighted facts,
--   c. keep only the best customer for each incoming row.
-- Choose the weights yourself, and write one comment for each weight: why is this fact worth this much?
-- Think about a name that is swapped, a nickname, a household that shares an address and a phone,
-- and a parent and a child with one name.
-- CHECK: Your query gives one row for each incoming row, with the columns incoming_id, customer_id and score.

-- EXERCISE 2:
-- Choose a threshold, and list the matches. Write the reason for the number in a comment: which
-- scores are below it, which are above it, and what would go wrong with a lower number or a higher one?
-- CHECK: Your result has the columns incoming_id, customer_id and score. It has no row with a score
-- below your threshold. Print it and read each row: would you let each of these matches change a
-- customer record? A customer that is wrong in the master is worse than a match that you missed.
