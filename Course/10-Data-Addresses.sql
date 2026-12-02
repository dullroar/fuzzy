-- Run me when: you do the addresses lesson. Run Course/00-Setup-Scripts.sql first
-- (from the repository root). Then run this file in DuckDB.
-- DuckDB joins text with || (not +), and has length() and left()/right() for LEN, LEFT and RIGHT.

-- Let's look at what we got.
SELECT DISTINCT Street FROM course.Customer ORDER BY Street;

-- What to do about those dups? We could try something like the
-- following, but this way lies madness past a certain point.
SELECT DISTINCT
    CASE
        WHEN right(Street, 7) = ' Street'
            THEN left(Street, length(Street) - 7) || ' St'
        WHEN right(Street, 5) = ' Lane'
            THEN left(Street, length(Street) - 5) || ' Ln'
        ELSE Street
    END AS "Street"
FROM course.Customer
ORDER BY 1;

-- This is worse:
SELECT DISTINCT
    replace(replace(Street, ' Street', ' St'), ' Lane', ' Ln') AS "Street"
FROM course.Customer
ORDER BY 1;

-- If all we want is to match, often this is the best way, although note still problem
-- with Sandy Lane vs. Ln. Can be combined with first technique for better success.
SELECT DISTINCT
    left(replace(translate(Street, '.,-', '   '), ' ', ''), 10) AS "Normalized Street Prefix"
FROM course.Customer
ORDER BY 1;
