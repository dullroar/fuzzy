-- Run me when: you review date functions. Run Course/00-Setup-Scripts.sql first
-- (from the repository root).
-- GETDATE() is now() in DuckDB. DATEPART, DATEADD and DATEDIFF are date_part, an INTERVAL and
-- date_diff. date_diff counts the boundaries it crosses (the year, the second), as DATEDIFF does.

-- Date stuff. The result changes every time you run it, because it starts from the clock.
-- now() has a time zone. CAST(now() AS TIMESTAMP) gives the plain local time that GETDATE gave.
SELECT
    Today                                                           AS "Now",
    date_part('year', Today)                                        AS "This year",
    CAST(Today + INTERVAL 107 DAY AS DATE)                          AS "107 days from today",
    CAST(Today - INTERVAL 1800 SECOND AS TIME)                      AS "Half an hour ago",
    /*
       If Today is always the 2nd parm of DATEDIFF, or the 1st parm of date_diff,
       then past events are always negative.
    */
    date_diff('year', Today, TIMESTAMP '1966-09-08 20:30:00')       AS "Years since Star Trek debuted",
    /*
       ...and hence future events are positive.
    */
    date_diff('year', Today, TIMESTAMP '2065-08-08 00:00:00')       AS "Birthday in the future"
FROM (SELECT CAST(now() AS TIMESTAMP) AS Today) AS Clock;

-- The same query for a fixed day, so that you can check your answer. Change the day and
-- watch the last two columns move.
SELECT
    date_part('year', Today)                                        AS "This year",
    CAST(Today + INTERVAL 107 DAY AS DATE)                          AS "107 days from today",
    CAST(Today - INTERVAL 1800 SECOND AS TIME)                      AS "Half an hour ago",
    date_diff('year', Today, TIMESTAMP '1966-09-08 20:30:00')       AS "Years since Star Trek debuted",
    date_diff('year', Today, TIMESTAMP '2065-08-08 00:00:00')       AS "Birthday in the future"
FROM (SELECT TIMESTAMP '2026-12-01 10:00:00' AS Today) AS Fixed;

-- Explicit and implicit conversions.
-- SQL Server has DECLARE. DuckDB has no variable type, so a one-row CTE holds the values.
-- DuckDB has no ISDATE. try_cast gives NULL for text that is not a date.
-- DuckDB reads only the ISO form (2023-04-01) in a CAST. 'April 1, 2023' and '1 APR 2023'
-- need strptime with a format, or try_cast gives NULL.
WITH Dates
AS
(
    SELECT
        '2023-04-01'          AS DateAsString,
        'Not a date'          AS BadDate,
        DATE '2023-04-01'     AS DateAsDate,
        TIMESTAMP '2023-04-01 00:00:00' AS DateAsDateTime,
        'April 1, 2023'       AS DateAsCulturalString,
        '1 APR 2023'          AS DateAsCulturalString2
)
SELECT
   /*
      My preferred way because you never know when you need to
      add another WHEN condition.
   */
    CASE try_cast(DateAsString AS DATE) IS NULL WHEN true THEN 'No' ELSE 'Yes' END
                                                        AS "DateAsString valid?",
    /*
       But if you are SURE your choice will only ever be
       true/false, you can use the if function (SQL Server: IIF).
    */
    if(try_cast(BadDate AS DATE) IS NULL, 'No', 'Yes') AS "BadDate valid?",
    CAST(DateAsString AS DATE)                          AS "Explicit CAST",
    DateAsDate                                          AS "Date as DATE",
    DateAsDateTime                                      AS "Date as DATETIME",
    try_cast(DateAsCulturalString AS DATE)              AS "CAST gives NULL",
    strptime(DateAsCulturalString, '%B %d, %Y')::DATE   AS "SQL handles it",
    strptime(DateAsCulturalString2, '%d %b %Y')::DATE   AS "In many flavors!"
FROM Dates;

-- How close do you need to get? More precision often isn't better!
-- The || operator joins text. SQL Server used +.
WITH Since
AS
(
    SELECT TIMESTAMP '1993-04-01 12:34:56' AS CustomerSince
)
SELECT
   'Valued customer since ' || CAST(date_part('year', CustomerSince) AS VARCHAR) AS "This?",
   'Valued customer since ' || CAST(CustomerSince AS VARCHAR)                      AS "Or This?"
FROM Since;

-- Use "windows" for determining if something happened near
-- "the same time" on two different systems, in our case
-- allowing a latency of 1000ms (one second).
WITH Events
AS
(
    SELECT
        TIMESTAMP '2023-04-01 12:34:56.123' AS Sys1Event1,
        TIMESTAMP '2023-04-01 12:34:57.005' AS Sys2Event1,
        TIMESTAMP '2023-04-01 13:45:37.231' AS Sys1Event2,
        TIMESTAMP '2023-04-01 13:45:38.305' AS Sys2Event2
)
SELECT
   CASE
      WHEN date_diff('millisecond', Sys1Event1, Sys2Event1) <= 1000 THEN 'Correlated?'
      ELSE 'Not correlated'
   END AS "Event 1 Forensics",
   CASE
      WHEN date_diff('millisecond', Sys1Event2, Sys2Event2) <= 1000 THEN 'Correlated?'
      ELSE 'Not correlated'
   END AS "Event 2 Forensics"
FROM Events;
