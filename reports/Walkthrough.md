# Zippto Night Owl | 20-minute walkthrough

## Minutes 0–2 · Start with the decision
“I would end the blanket fee waiver and pause expansion. Night delivery lost about ₹6.32 lakh in eight weeks. Customers ordered more with free delivery, but the extra orders did not pay for the lost fees.”

Open Performance. Choose Night. Show 29,343 orders, ₹475.08 average basket, 85.72% repeat and 80.31% on time. Change the city to Hyderabad and show the ₹52.14 loss per order. Clear the city before showing network figures.

## Minutes 2–6 · Explain one cleaning decision
Open data_cleaning/clean.sql. One row in the raw file is an event. One row in facts is a delivered order. Explain why those counts differ.

- “Some copies had a different city spelling or time format. Exact duplicate removal caught only 1,133 of the 3,702 repeats. I checked that the normalised times and financial fields agreed, then kept one record per event ID.”
- “A timestamp ending in Z is UTC. A 19:00 UTC order on 27 September becomes 00:30 IST on 28 September. That changes both the launch and night labels. An order at exactly 04:00 is day.”
- “I kept the refund suffix until after deduplication. I attached the refund to its original order, so a later refund cannot create a second night order.”
- “I used the store city and checked customer and rider records. I kept blank promo codes because discount already records the money.”

Show the audit waterfall on page 4. The 917 raw tests include repeated records. That is why the removal step drops 900.

## Minutes 6–10 · Rebuild the money
Open Unit economics. In the Night view, explain the waterfall in rupees per order.

1. The average basket is 475.08. Subtract 10.84 of discounts. Keep 22% and add 11.58 in average fees. Revenue is 113.71 after rounding.
2. Subtract 58 for the rider and 7 for packaging. This leaves 48.71.
3. Each of 16 stores costs 2,300 for 56 nights. Divide 2,060,800 by 29,343 for the network average of 70.23. This leaves a loss of 21.52.
4. For individual orders use their own shift’s cost divided by its volume. Calculate that before filtering. The calendar charges a shift even if nobody buys. All 896 shifts had sales.

**Why keep refunds separate?** The supplied formula uses 22% of GMV less discount plus the fee. Refunds reduce net GMV. Page 2 also tests a lower goods base.

**What could change the decision?** At the same mix a shift needs 2,300 / 48.71, about 48 deliveries. Closing a nearby store may lengthen trips. Test the change before projecting savings.

## Minutes 10–15 · Defend the experiment
Show Experiment and open analysis/build.py at the user table. Start with all 42,000 assigned users. A left join keeps people with zero purchases. Filtering purchases before forming the denominator would bias the comparison.

- Free users placed 15,754 / 21,098 = 0.7467 orders each. Paid users placed 13,589 / 20,902 = 0.6501. Divide the first rate by the second and subtract one for 14.85% lift.
- Conversion is the share with any night delivery. Its change was +0.35 percentage points. The interval spans zero. AOV is also inconclusive.
- For each user, sum night revenue less rider and packaging. Compare group means. Free delivery reduced this by ₹12.48 per assigned user. Shared store costs stay fixed if the schedule stays fixed. Allocated margin describes how costs were shared and depends on other people’s orders.
- Randomisation checks cover group size, city mix and pre-launch behaviour. Passing checks cannot rule out every problem. Shared stores may cause congestion. The fee experiment does not identify the effect of launching nights.
- In effect(), the standard error measures how noisy the difference is. Add the two group variances of the mean and take the square root. Use difference ± 1.96 standard errors. For AOV, each user contributes (their GMV minus group AOV times their orders) divided by mean orders per user. This keeps repeated purchases together.
- Compare each person’s weekly average in weeks 5–8 with weeks 1–4. Then compare those changes across arms. The gap fell by 0.0119 orders per user per week. This is stronger evidence than comparing two separate p-values.

## Minutes 15–18 · Show the bonuses
Daytime orders were almost equal after launch. Night buyers chose to buy at night, so that comparison alone is descriptive. The randomised daytime estimate also includes zero in its interval.

Only eight weeks of night sales exist. Last-week persistence beat the four-week mean on rolling validation. Forecast 3,538 per week under unchanged conditions. Only one four-week test period exists. Fees, holidays and capacity can move demand.

In Ask the data, try “night margin by city” and “repeat by arm”. Explain that the local parser selects predefined SQL, shows the query and respects current filters. It cannot answer unrestricted questions.

## Minutes 18–20 · Show your checks
Open tests/verify.py and tests/test_app.py. The second calculation keeps the last copy and uses a separate calendar-cost formula. It agrees with every SQL answer. The app tests exercise all pages, filters and drill-down.

**Where was AI wrong?** Its first week formula grouped too many days into launch week. The 33,540 day orders looked nearly double a normal week. Counting whole seven-day blocks from launch corrected the figure to 18,008. Show the floor expression in data_cleaning/clean.sql.

Practise in your own words. Only claim checks you can demonstrate. End with a paid pilot and a four-week review of shift margin, on-time delivery, repeat demand and daytime sales.
