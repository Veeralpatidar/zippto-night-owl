-- Q02. Which cities had the highest sales after refunds?
-- Answer: 1. Bengaluru ₹32,123,771.74
--         2. Mumbai ₹29,164,027.49
--         3. Gurugram ₹17,017,372.66
--         4. Hyderabad ₹16,815,852.52
-- Refunds are linked to the original delivery and stored as positive amounts.
-- Run data_cleaning/clean.sql first in the same DuckDB session.

SELECT
    RANK() OVER (ORDER BY SUM(gmv - refund) DESC) AS position,
    city,
    SUM(gmv - refund) AS net_gmv
FROM post
GROUP BY city
ORDER BY position;
