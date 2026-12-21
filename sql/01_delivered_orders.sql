-- Q01. How many deliveries remained after cleaning all 16 weeks?
-- Answer: 316,981
-- Use all cleaned deliveries, including the eight weeks before launch.
-- Run data_cleaning/clean.sql first in the same DuckDB session.

SELECT COUNT(*) AS orders
FROM facts;
