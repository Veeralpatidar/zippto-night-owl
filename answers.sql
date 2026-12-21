-- 01 Clean deliveries over 16 weeks
select count(*) as orders from facts;
-- 02 Net GMV by city in INR
select rank() over(order by sum(gmv-refund) desc) as position, city, sum(gmv-refund) as net_gmv from post group by city order by 1;
-- 03 Night share (%)
select 100*avg((band='Night')::int) as night_pct from post;
-- 04 Gross AOV (INR)
select band,avg(gmv) as aov from post group by band order by band;
-- 05 On time (%)
select band,100*avg(on_time::int) as on_time_pct from post group by band order by band;
-- 06 Contribution per order (INR)
select band,(sum(revenue-rider-pack)-if(band='Night',(select sum(cost) from nights),0))/count(*) as cm_per_order from post group by band order by band;
-- 07 Lowest night contribution per order (INR)
select city,avg(cm) as cm_per_order from post where band='Night' group by city order by 2 limit 1;
-- 08 Night buyers with two or more orders (%)
select 100*avg((n>=2)::int) as repeat_pct from (select customer_id,count(*) n from post where band='Night' group by customer_id);
-- 09 Refunded share of GMV (%)
select band,100*sum(refund)/sum(gmv) as refund_pct from post group by band order by band;
-- 10 Extra rows across all event IDs
select count(*)-count(distinct order_id) as duplicates from src;
-- 11 UTC timestamps before cleaning
select count(*) as utc_rows from src where ends_with(created_at,'Z');
-- 12 Night orders per assigned user and relative lift (%)
with rates as (select experiment_group,count(p.order_id)/count(distinct a.customer_id) as freq from assignments a left join post p on p.customer_id=a.customer_id and p.band='Night' group by 1)
select max(freq) filter(experiment_group='free_delivery') as free, max(freq) filter(experiment_group='control') as control,100*(free/control-1) as lift_pct from rates;
