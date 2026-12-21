-- Q06. How much did each delivery earn or lose?
-- Answer: Night −₹21.52
--         Day +₹97.17
-- Charge every scheduled store-night, including shifts with zero orders.
-- Run data_cleaning/clean.sql first in the same DuckDB session.

SELECT
    band,
    (
        SUM(revenue - rider - pack)
        - CASE WHEN band = 'Night' THEN (SELECT SUM(cost) FROM nights)
               ELSE 0 END
    ) / COUNT(*) AS cm_per_order
FROM post
GROUP BY band
ORDER BY band;
