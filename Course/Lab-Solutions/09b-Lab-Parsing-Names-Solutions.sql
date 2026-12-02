-- Run me when: you want to check your answer to the parsing names lab. Run
-- Course/00-Setup-Scripts.sql first (from the repository root).
-- DuckDB is case sensitive: 'Jr' is not 'JR'. upper() makes the suffix test give the result you expect.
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

-- SOLUTION 1 (steps 1 and 2: the split of each name, with the hyphen still in it):
-- The suffix is the last word, and only when the name has more than one word and the
-- last word is II, III, IV, JR or SR. The last word is found with a regular expression, so a
-- name of three words ("Smith Jones Jr") keeps its first two words.
WITH RemovePunctuation
AS
(
    SELECT
        replace(translate(LastName, '.,', '^^'), '^', '') AS "LastName"
    FROM course.Customer
), -- SELECT * FROM RemovePunctuation,
Classify
AS
(
    SELECT
        CASE
            WHEN strpos(LastName, ' ') > 0
                 AND upper(regexp_extract(LastName, '[^ ]+$')) IN ('II', 'III', 'IV', 'JR', 'SR')
                 THEN regexp_replace(LastName, ' +[^ ]+$', '')
            ELSE LastName
        END AS "LastName",
        CASE
            WHEN strpos(LastName, ' ') > 0
                 AND upper(regexp_extract(LastName, '[^ ]+$')) IN ('II', 'III', 'IV', 'JR', 'SR')
                 THEN regexp_extract(LastName, '[^ ]+$')
            ELSE ''
        END AS "Suffix"
    FROM RemovePunctuation
) -- SELECT * FROM Classify
SELECT LastName, Suffix FROM Classify ORDER BY LastName, Suffix;

-- SOLUTION 2 (step 3: the most popular last names, with the hyphen replaced by a space):
WITH RemovePunctuation
AS
(
    SELECT
        replace(translate(LastName, '.,', '^^'), '^', '') AS "LastName"
    FROM course.Customer
),
Classify
AS
(
    SELECT
        CASE
            WHEN strpos(LastName, ' ') > 0
                 AND upper(regexp_extract(LastName, '[^ ]+$')) IN ('II', 'III', 'IV', 'JR', 'SR')
                 THEN regexp_replace(LastName, ' +[^ ]+$', '')
            ELSE LastName
        END AS "LastName",
        CASE
            WHEN strpos(LastName, ' ') > 0
                 AND upper(regexp_extract(LastName, '[^ ]+$')) IN ('II', 'III', 'IV', 'JR', 'SR')
                 THEN regexp_extract(LastName, '[^ ]+$')
            ELSE ''
        END AS "Suffix"
    FROM RemovePunctuation
),
ReplaceHyphens
AS
(
    SELECT
        replace(LastName, '-', ' ') AS "LastName",
        Suffix
    FROM Classify
) -- SELECT * FROM ReplaceHyphens
SELECT
    LastName,
    count(*) AS "Total"
FROM ReplaceHyphens
GROUP BY LastName
ORDER BY 2 DESC, LastName;
