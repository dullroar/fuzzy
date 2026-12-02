-- Run me when: you want to see the INSERT statements that the first SELECT in file 17b writes.
-- Run Course/00-Setup-Scripts.sql and Course/17a-Code-Generated-CREATEs.sql first (from the repository root).
-- These ten statements fill backup.Customer. O'Fallon has a doubled quote, and the NULL values are NULL.
INSERT INTO backup.Customer VALUES('Jim', 'Lehmer', '123 Main St', 'Raton', 'NM', NULL, '575-555-2345', '5', '2315.14');
INSERT INTO backup.Customer VALUES('Jones', 'Steve', 'Box 11, Rural Route HH', 'Podunk', 'MI', '48624', '906 555 3840', '2', '983.45');
INSERT INTO backup.Customer VALUES('McDunnough Sr', 'Herbert', '897 Sandy Ln', 'Tempe', 'AZ', '85281', '480-555-2057', '7', '16343.25');
INSERT INTO backup.Customer VALUES('McDunnough', 'Edwina', '897 Sandy Ln', 'Tempe', 'AZ', '85281', '555-2057', NULL, NULL);
INSERT INTO backup.Customer VALUES('McDunnough', 'Herb', '897 Sandy Lane', 'Tempe', 'AZ', '85281', '480-555-2094', '3', '765.87');
INSERT INTO backup.Customer VALUES('McDunnough, Jr.', 'Herbert', '897 Sandy Ln', 'Tempe', 'AZ', '85281', '(480) 555-2094', '1', '1092.34');
INSERT INTO backup.Customer VALUES('Smith Jones', 'Jane', '4356 Blue Street', 'OFallon', 'MO', '63366', NULL, '1', '25.99');
INSERT INTO backup.Customer VALUES('Smith', 'John', 'One Apple Park Way', 'Cupertino', 'CA', '95014', '(408) 555-9812', '0', '0.00');
INSERT INTO backup.Customer VALUES('Smith', 'Jon', '2345 Broadway Ave', 'New York', 'NY', '10024', '212-555-5648', '1', '149.95');
INSERT INTO backup.Customer VALUES('Smith-Jones', 'Jason', '4356 Blue St', 'O''Fallon', 'MO', '63366', '618-555-0148 use this # for Jane, too', '4', '3213.01');

-- Check the copy: the rows in course.Customer that are not in backup.Customer. The answer is no rows.
SELECT * FROM course.Customer
EXCEPT
SELECT * FROM backup.Customer;
