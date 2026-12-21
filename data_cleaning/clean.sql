create table src as select o.*, s.city as canonical, night_enabled,
case when ends_with(created_at,'Z') then strptime(created_at,'%Y-%m-%dT%H:%M:%SZ') + interval '330 minutes'
else created_at::timestamp end as ist
from read_csv('raw/orders.csv',types={'created_at':'VARCHAR','gmv':'DECIMAL(12,2)','discount':'DECIMAL(12,2)','delivery_fee':'DECIMAL(12,2)'}) o
left join 'raw/stores.csv' s using(store_id);
create table events as select * from src qualify row_number() over(partition by order_id order by source_system, city)=1;
create table assignments as select * from 'raw/experiment_assignment.csv';
create table base as
select d.order_id,d.rider_id,d.customer_id,d.store_id,d.canonical city,d.night_enabled,d.ist,
d.ist::date as dt,hour(d.ist) as hr,if(hour(d.ist)<4,'Night','Day') as band,
floor((d.ist::date-date '2026-09-28')/7)::int+1 as wk,
d.gmv,d.discount,d.delivery_fee,coalesce(-r.gmv,0) as refund,
d.delivered_minutes<=d.promised_minutes as on_time,a.experiment_group as arm,
c.rider_cost_per_order as rider,k.packaging_cost_per_order as pack,
k.gross_margin_on_goods*(d.gmv-d.discount)+d.delivery_fee as revenue
from events d left join events r on r.order_id=d.order_id||'-R' and r.status='REFUNDED' and not r.is_test
left join assignments a on a.customer_id=d.customer_id
left join 'raw/cost_rider_by_hour.csv' c on c.hour=hour(d.ist)
cross join 'raw/cost_sheet.json' k
where d.status='DELIVERED' and not d.is_test;
create table nights as
select s.city,s.store_id,t::date dt,count(b.order_id) as n,
max(k.night_store_cost_per_store_per_night_inr) as cost
from 'raw/stores.csv' s cross join generate_series(date '2026-09-28',date '2026-11-22',interval 1 day) days(t)
cross join 'raw/cost_sheet.json' k
left join base b on b.store_id=s.store_id and b.dt=t and b.band='Night'
where s.night_enabled group by 1,2,3;
-- A closed sales ledger cannot represent an empty shift. Keep its cost on nights
-- and share any idle amount across the same city/week for dashboard attribution.
create table facts as
with joined as (
select b.*,coalesce(n.cost/n.n,0) as direct,
count(*) over(partition by b.city,b.wk,b.band) as volume
from base b left join nights n on b.store_id=n.store_id and b.dt=n.dt and b.band='Night'
), idle as (
select city, floor((dt-date '2026-09-28')/7)::int+1 as wk,sum(cost) as unused
from nights where n=0 group by 1,2)
select j.* exclude(direct,volume),direct+if(band='Night',coalesce(unused,0)/volume,0) as fixed,
revenue-rider-pack-fixed as cm from joined j left join idle using(city,wk);
create view post as select * from facts where ist>=timestamp '2026-09-28 00:00:00';
