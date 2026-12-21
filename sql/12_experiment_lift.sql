-- Q12. How did free delivery affect night orders per assigned user?
-- Answer: Free 0.746706
--         Control 0.650129
--         Lift +14.85%
-- Keep every assigned user, including people with zero night orders.
-- Run data_cleaning/clean.sql first in the same DuckDB session.

WITH rates AS (
    SELECT
        a.experiment_group,
        COUNT(p.order_id) / COUNT(DISTINCT a.customer_id) AS freq
    FROM assignments AS a
    LEFT JOIN post AS p
        ON p.customer_id = a.customer_id
        AND p.band = 'Night'
    GROUP BY a.experiment_group
)
SELECT
    MAX(freq) FILTER (WHERE experiment_group = 'free_delivery') AS free,
    MAX(freq) FILTER (WHERE experiment_group = 'control') AS control,
    100 * (free / control - 1) AS lift_pct
FROM rates;
