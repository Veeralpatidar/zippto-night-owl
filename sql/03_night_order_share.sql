-- Q03. What share of deliveries were at night?
-- Answer: 16.89% (29,343 of 173,726)
-- Each night delivery contributes 1 and each day delivery contributes 0.
-- Run data_cleaning/clean.sql first in the same DuckDB session.

SELECT 100 * AVG((band = 'Night')::INT) AS night_pct
FROM post;
