-- Run with DuckDB from the repository root.
-- App timestamps are local IST; legacy POS timestamps ending in Z are UTC.
CREATE OR REPLACE VIEW raw_orders AS
SELECT * FROM read_csv_auto('data/raw/orders.csv', header=true);

CREATE OR REPLACE VIEW staged_orders AS
SELECT *,
  CASE WHEN right(CAST(created_at AS VARCHAR), 1) = 'Z'
       THEN CAST(timezone('Asia/Kolkata', CAST(created_at AS TIMESTAMPTZ)) AS TIMESTAMP)
       ELSE CAST(created_at AS TIMESTAMP) END AS created_at_ist,
  CASE lower(trim(city))
    WHEN 'mumbai' THEN 'Mumbai' WHEN 'bombay' THEN 'Mumbai'
    WHEN 'bengaluru' THEN 'Bengaluru' WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru'
    WHEN 'gurugram' THEN 'Gurugram' WHEN 'gurgaon' THEN 'Gurugram'
    WHEN 'hyderabad' THEN 'Hyderabad' WHEN 'hyd' THEN 'Hyderabad'
    ELSE initcap(trim(city)) END AS city_clean
FROM raw_orders;

CREATE OR REPLACE VIEW deduped_orders AS
SELECT * EXCLUDE (rn) FROM (
  SELECT *, row_number() OVER (PARTITION BY order_id
    ORDER BY CASE WHEN source_system='app' THEN 1 ELSE 0 END DESC) rn
  FROM staged_orders
) WHERE rn=1;

CREATE OR REPLACE VIEW clean_orders AS
SELECT *, hour(created_at_ist) AS order_hour,
  CAST(created_at_ist AS DATE) AS order_date,
  CASE WHEN hour(created_at_ist) BETWEEN 0 AND 3 THEN 'Night' ELSE 'Day' END AS hour_band
FROM deduped_orders
WHERE NOT coalesce(CAST(is_test AS BOOLEAN), false) AND status='DELIVERED';

CREATE OR REPLACE VIEW since_launch_delivered AS
SELECT * FROM clean_orders WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00';

CREATE OR REPLACE VIEW rider_costs AS
SELECT * FROM read_csv_auto('data/raw/cost_rider_by_hour.csv', header=true);

CREATE OR REPLACE VIEW delivered_with_costs AS
SELECT d.*, r.rider_cost_per_order,
  (d.gmv-d.discount)*0.22+d.delivery_fee AS net_revenue,
  ((d.gmv-d.discount)*0.22+d.delivery_fee)-r.rider_cost_per_order-7.0 AS variable_cm
FROM since_launch_delivered d LEFT JOIN rider_costs r ON d.order_hour=r.hour;

CREATE OR REPLACE VIEW linked_refunds AS
SELECT p.order_id AS parent_order_id, p.city_clean AS city, p.hour_band,
  abs(CAST(r.gmv AS DOUBLE)) AS refund_gmv
FROM deduped_orders r JOIN clean_orders p
  ON regexp_replace(CAST(r.order_id AS VARCHAR), '-R$', '')=p.order_id
WHERE r.status='REFUNDED' AND NOT coalesce(CAST(r.is_test AS BOOLEAN), false)
  AND p.created_at_ist >= TIMESTAMP '2026-09-28 00:00:00';

CREATE OR REPLACE VIEW experiment_night_counts AS
SELECT a.customer_id, a.experiment_group, count(n.order_id) AS night_orders
FROM read_csv_auto('data/raw/experiment_assignment.csv', header=true) a
LEFT JOIN delivered_with_costs n
  ON a.customer_id=n.customer_id AND n.hour_band='Night'
GROUP BY a.customer_id, a.experiment_group;
