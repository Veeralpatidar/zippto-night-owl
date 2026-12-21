-- Q07. Which city lost the most per night delivery?
-- Answer: Hyderabad −₹52.14
-- Compare average contribution per order after store costs.
-- Run data_cleaning/clean.sql first in the same DuckDB session.

SELECT
    city,
    AVG(cm) AS cm_per_order
FROM post
WHERE band = 'Night'
GROUP BY city
ORDER BY cm_per_order
LIMIT 1;
