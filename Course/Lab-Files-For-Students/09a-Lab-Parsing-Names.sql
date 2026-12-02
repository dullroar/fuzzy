-- Run me when: you do the parsing names lab. Run Course/Lab-Files-For-Students/00-Setup-Scripts.sql first
-- (from the repository root). Write your answers below the exercise, and run them in DuckDB.
-- DuckDB is case sensitive: 'Jr' is not 'JR'. Use upper() when you test a suffix.
-- DuckDB has strpos(text, part) where SQL Server has CHARINDEX(part, text).

-- Enhancing the SQL functions lab to make it more real world.
SELECT LastName FROM course.Customer ORDER BY LastName;

-- EXERCISE 1:
-- We see multiple problems with even the very short list of ten
-- last names we have:
-- 1. First name in last name field - we will ignore that for now.
-- 2. Suffixes. Note:
--    a. One is delimited by only a space and has no punctuation.
--    b. One is delimted by ", " (comma-and-space) and has a period
--       following "Jr."
-- 3. Hyphenated names.
-- 4. Compound name that isn't hyphenated. Mustn't confuse the second one
--    for a suffix!
-- Given that, you should:
-- 1. Split the field into LastName and Suffix fields. Make Suffix an
--    empty string ('') instead of NULL if it is missing.
-- 2. Remove all punctuation except "-" (hyphenated names), which you should
--    replace with a space.
-- 3. Display in descending order the most popular last names.
-- CHECK: Step 1 gives 10 rows and 2 columns (LastName, Suffix), and no Suffix is NULL.
-- Exactly 2 rows have a Suffix that is not empty.
-- CHECK: Step 3 gives 5 rows and 2 columns (LastName and a count named Total).
-- No LastName in the result has a punctuation mark or a suffix in it.
