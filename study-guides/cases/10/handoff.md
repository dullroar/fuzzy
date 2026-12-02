# Handoff for chapter 10 (The Big Score)

No defect in a case. One weakness of the design, for the owner to decide.

| Case ID | What is wrong | Evidence |
| --- | --- | --- |
| NB10-C035-ties | The chapter score of a customer is built from the whole import table, so the points can come from different import rows. Customer 508 (Jerry Zurcher) scores 5 in the chapter and counts in the 20 customers at 5. The best single import row gives only 4 (the first name point comes from rows 4 and 12, which are other people). | SG10-EX4-MIX and SG10-EX4-SOURCES. A pair score has no such mixing (SG10-SC1-ZURCHER gives 4). |

The chapter text says 20 customers score 5. That count is right for the query as written. This guide does not change it.
