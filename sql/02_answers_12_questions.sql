-- Execute after sql/01_clean_and_model.sql.
-- Q1
SELECT count(*) AS cleaned_delivered_orders FROM clean_orders;
-- Q2: delivered GMV less linked refunds by city
WITH g AS (SELECT city_clean city, sum(gmv) delivered_gmv FROM since_launch_delivered GROUP BY 1),
r AS (SELECT city, sum(refund_gmv) refund_gmv FROM linked_refunds GROUP BY 1)
SELECT g.city, g.delivered_gmv-coalesce(r.refund_gmv,0) net_gmv
FROM g LEFT JOIN r USING(city) ORDER BY net_gmv DESC;
-- Q3
SELECT 100.0*count(*) FILTER(WHERE hour_band='Night')/count(*) night_share_pct FROM since_launch_delivered;
-- Q4
SELECT hour_band, avg(gmv) aov_inr FROM since_launch_delivered GROUP BY 1;
-- Q5
SELECT hour_band, 100.0*avg(CASE WHEN delivered_minutes<=promised_minutes THEN 1.0 ELSE 0.0 END) on_time_pct
FROM since_launch_delivered GROUP BY 1;
-- Q6: include all enabled store-nights in the fixed-cost denominator
WITH dates AS (SELECT date_diff('day', DATE '2026-09-28', CAST(max(created_at_ist) AS DATE))+1 calendar_nights FROM since_launch_delivered),
fixed AS (SELECT count(*)*calendar_nights*2300.0 fixed_cost FROM read_csv_auto('data/raw/stores.csv',header=true) CROSS JOIN dates WHERE night_enabled),
totals AS (SELECT hour_band,count(*) orders,sum(variable_cm) variable_cm FROM delivered_with_costs GROUP BY 1)
SELECT t.hour_band,(t.variable_cm-CASE WHEN t.hour_band='Night' THEN f.fixed_cost ELSE 0 END)/t.orders cm_per_order_inr
FROM totals t CROSS JOIN fixed f;
-- Q7
WITH enabled AS (SELECT CASE lower(trim(city)) WHEN 'bengaluru' THEN 'Bengaluru' WHEN 'mumbai' THEN 'Mumbai'
WHEN 'gurugram' THEN 'Gurugram' WHEN 'hyderabad' THEN 'Hyderabad' ELSE initcap(trim(city)) END city,count(*) enabled_stores
FROM read_csv_auto('data/raw/stores.csv',header=true) WHERE night_enabled GROUP BY 1),
dates AS (SELECT date_diff('day',DATE '2026-09-28',CAST(max(created_at_ist) AS DATE))+1 calendar_nights FROM since_launch_delivered),
c AS (SELECT city_clean city,count(*) orders,sum(variable_cm) variable_cm FROM delivered_with_costs WHERE hour_band='Night' GROUP BY 1)
SELECT c.city,(c.variable_cm-e.enabled_stores*d.calendar_nights*2300.0)/c.orders cm_per_order_inr
FROM c JOIN enabled e USING(city) CROSS JOIN dates d ORDER BY cm_per_order_inr LIMIT 1;
-- Q8
WITH c AS (SELECT customer_id,count(*) n FROM since_launch_delivered WHERE hour_band='Night' GROUP BY 1)
SELECT 100.0*avg(CASE WHEN n>=2 THEN 1.0 ELSE 0.0 END) night_repeat_rate_pct FROM c;
-- Q9
WITH g AS (SELECT hour_band,sum(gmv) delivered_gmv FROM since_launch_delivered GROUP BY 1),
r AS (SELECT hour_band,sum(refund_gmv) refund_gmv FROM linked_refunds GROUP BY 1)
SELECT g.hour_band,100.0*coalesce(r.refund_gmv,0)/g.delivered_gmv refund_rate_pct
FROM g LEFT JOIN r USING(hour_band);
-- Q10
SELECT count(*)-count(DISTINCT order_id) duplicate_rows_removed FROM raw_orders;
-- Q11
SELECT count(*) utc_stamped_rows FROM raw_orders WHERE right(CAST(created_at AS VARCHAR),1)='Z';
-- Q12
WITH means AS (SELECT experiment_group,avg(night_orders) orders_per_assigned_user FROM experiment_night_counts GROUP BY 1)
SELECT max(orders_per_assigned_user) FILTER(WHERE experiment_group='free_delivery') free_delivery_orders_per_user,
max(orders_per_assigned_user) FILTER(WHERE experiment_group='control') control_orders_per_user,
100.0*(max(orders_per_assigned_user) FILTER(WHERE experiment_group='free_delivery')/
max(orders_per_assigned_user) FILTER(WHERE experiment_group='control')-1) lift_pct FROM means;
