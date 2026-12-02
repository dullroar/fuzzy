-- Run me when: you do the parsing phone numbers lab. Run Course/Lab-Files-For-Students/00-Setup-Scripts.sql first
-- (from the repository root). Write your answers below the exercise, and run them in DuckDB.
-- DuckDB has no table variable (DECLARE @Phone TABLE): the table below is a normal table in the
-- schema course. Run the statement again, and it makes the table new.
-- DuckDB has substring(text, start, length) and regexp_replace(text, pattern, replacement, 'g').
-- 'g' means every match. The pattern '[^0-9]' means any character that is not a digit.

-- You are starting to see a pattern, and phone numbers (or email addresses, for that
-- matter) are no different. "Normalize" them, then parse them for useful information.
-- This pattern repeats because it is so useful for data quality and matching purposes.
-- Consider the following:
CREATE OR REPLACE TABLE course.Phone AS
SELECT PhoneNumber
FROM (VALUES
    ('888-555-1234'),
    ('(888) 555-1234'),
    ('888 555 1234'),
    ('8885551234'),
    ('(888) 555-1234 x567'),
    ('888-555-1234 ext. 890'),
    ('888-555-1234,,0'),
    ('555-1234'),
    (''),
    (CAST(NULL AS VARCHAR))
) AS t(PhoneNumber);

SELECT * FROM course.Phone ORDER BY PhoneNumber NULLS FIRST;

-- EXERCISE 1:
-- 1. Ignore any pattently invalid or empty phone numbers - exclude from further processing.
--    Note that invalid includes not having area code, exchange and number components.
-- 2. Normalize the phone number punctuation.
-- 3. If the phone number length is at least 10 digits, parse it as follows:
--    AreaCode - first three digits
--    Exchange - next three digits
--    Number - next four digits
--    Remainder - everything following
-- 4. Can you parse or classify the remainder into anything useful? In all three cases they
--    represent an extension in various formats (the last being modem "AT" commands that
--    many modern cell phones and PBX systems still understand - in this case to pause a few
--    seconds then dial the operator at the number reached).
-- CHECK: 7 rows (the three bad values are gone). The columns are AreaCode, Exchange, Number and the
-- extension. Every row has the same area code, exchange and number. 4 rows have no extension.
