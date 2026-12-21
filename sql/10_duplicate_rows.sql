-- Q10. How many duplicate event rows were removed?
-- Answer: 3,702
-- Count extra copies of each event ID before filtering out test data.
-- Run data_cleaning/clean.sql first in the same DuckDB session.

SELECT COUNT(*) - COUNT(DISTINCT order_id) AS duplicates
FROM src;
