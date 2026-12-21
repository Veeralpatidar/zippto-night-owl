-- Q05. What percentage arrived on time?
-- Answer: Night 80.31%
--         Day 66.58%
-- A delivery at exactly the promised time counts as on time.
-- Run data_cleaning/clean.sql first in the same DuckDB session.

SELECT
    band,
    100 * AVG(on_time::INT) AS on_time_pct
FROM post
GROUP BY band
ORDER BY band;
