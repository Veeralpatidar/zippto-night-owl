-- Q11. How many raw timestamps used UTC?
-- Answer: 102,224
-- The original time string ends in Z for UTC events.
-- Run data_cleaning/clean.sql first in the same DuckDB session.

SELECT COUNT(*) AS utc_rows
FROM src
WHERE ends_with(created_at, 'Z');
