-- Q04. What was the average basket value?
-- Answer: Night ₹475.08
--         Day ₹575.30
-- Use gross merchandise value before discounts and refunds.
-- Run data_cleaning/clean.sql first in the same DuckDB session.

SELECT
    band,
    AVG(gmv) AS aov
FROM post
GROUP BY band
ORDER BY band;
