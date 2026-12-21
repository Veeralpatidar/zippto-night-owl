-- Q08. How many night buyers ordered at least twice?
-- Answer: 85.72% (7,687 of 8,968)
-- Count each buyer once in the denominator, regardless of order count.
-- Run data_cleaning/clean.sql first in the same DuckDB session.

WITH night_buyers AS (
    SELECT customer_id, COUNT(*) AS visits
    FROM post
    WHERE band = 'Night'
    GROUP BY customer_id
)
SELECT 100 * AVG((visits >= 2)::INT) AS repeat_pct
FROM night_buyers;
