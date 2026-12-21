-- Q09. What share of gross sales was refunded?
-- Answer: Night 2.72%
--         Day 1.81%
-- Divide total refunded value by total GMV within each band.
-- Run data_cleaning/clean.sql first in the same DuckDB session.

SELECT
    band,
    100 * SUM(refund) / SUM(gmv) AS refund_pct
FROM post
GROUP BY band
ORDER BY band;
