# Zippto Night Owl | 12 SQL answers

Open a question to see the answer, calculation and DuckDB query.

| No. | Question | Answer |
|---|---|---|
| 01 | [How many deliveries remained after cleaning all 16 weeks?](01_delivered_orders.sql) | 316,981 |
| 02 | [Which cities had the highest sales after refunds?](02_net_gmv_by_city.sql) | 1. Bengaluru ₹32,123,771.74<br>2. Mumbai ₹29,164,027.49<br>3. Gurugram ₹17,017,372.66<br>4. Hyderabad ₹16,815,852.52 |
| 03 | [What share of deliveries were at night?](03_night_order_share.sql) | 16.89% (29,343 of 173,726) |
| 04 | [What was the average basket value?](04_average_order_value.sql) | Night ₹475.08<br>Day ₹575.30 |
| 05 | [What percentage arrived on time?](05_on_time_rate.sql) | Night 80.31%<br>Day 66.58% |
| 06 | [How much did each delivery earn or lose?](06_contribution_per_order.sql) | Night −₹21.52<br>Day +₹97.17 |
| 07 | [Which city lost the most per night delivery?](07_lowest_night_margin.sql) | Hyderabad −₹52.14 |
| 08 | [How many night buyers ordered at least twice?](08_night_repeat_rate.sql) | 85.72% (7,687 of 8,968) |
| 09 | [What share of gross sales was refunded?](09_refund_rate.sql) | Night 2.72%<br>Day 1.81% |
| 10 | [How many duplicate event rows were removed?](10_duplicate_rows.sql) | 3,702 |
| 11 | [How many raw timestamps used UTC?](11_utc_timestamps.sql) | 102,224 |
| 12 | [How did free delivery affect night orders per assigned user?](12_experiment_lift.sql) | Free 0.746706<br>Control 0.650129<br>Lift +14.85% |

## Run one question

From the repo root, put the dataset files in `raw/`. In the DuckDB CLI, run these lines in the same session.

```sql
.read clean.sql
.read sql/06_contribution_per_order.sql
```

Change the second filename to run another question. The files return full precision. Displayed answers are rounded.

Night runs from midnight up to 4 am IST. Questions 2–9 and 12 use deliveries since 28 September 2026.

[Cleaning SQL](../clean.sql) · [All queries](../answers.sql) · [Results CSV](../out/answers.csv) · [Report](../Report.pdf)
