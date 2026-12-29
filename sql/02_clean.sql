-- 02_clean.sql : profile the raw extract, clean it, and build the sales fact table

-- A. What is wrong with the raw data?
SELECT COUNT(*)                                                       AS raw_rows,
       COUNT(*) - COUNT(DISTINCT order_line_id)                       AS duplicate_rows,
       SUM(order_id = 'TEST')                                         AS test_rows,
       SUM(order_date LIKE '%/%')                                     AS dd_mm_yyyy_dates,
       SUM(sku <> UPPER(REPLACE(TRIM(sku), '_', '-')))                AS badly_formatted_skus,
       SUM(region NOT IN ('North','South','East','West'))             AS nonstandard_regions,
       SUM(discount_pct = '')                                         AS blank_discounts
FROM sales_raw;

-- B. Clean it
DROP VIEW IF EXISTS sales_clean;
CREATE VIEW sales_clean AS
WITH deduped AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY order_line_id ORDER BY order_line_id) AS rn
    FROM sales_raw
    WHERE order_id <> 'TEST' AND CAST(quantity AS INTEGER) > 0
)
SELECT d.order_line_id, d.order_id,
       CASE WHEN d.order_date LIKE '%/%'          -- 25/12/2025 -> 2025-12-25
            THEN SUBSTR(d.order_date,7,4)||'-'||SUBSTR(d.order_date,4,2)||'-'||SUBSTR(d.order_date,1,2)
            ELSE d.order_date END                                     AS order_date,
       d.customer_id,
       UPPER(REPLACE(TRIM(d.sku), '_', '-'))                          AS sku,
       d.channel_name,
       NULLIF(d.store_id, '')                                         AS store_id,
       CASE UPPER(SUBSTR(d.region,1,1)) WHEN 'N' THEN 'North' WHEN 'S' THEN 'South'
                                        WHEN 'E' THEN 'East'  ELSE 'West' END AS region,
       CAST(d.quantity AS INTEGER)                                    AS quantity,
       CAST(d.unit_mrp AS REAL)                                       AS unit_mrp,
       -- blank discount: use the promotion's rate if there was a promo code, otherwise 0
       CASE WHEN d.discount_pct = '' THEN COALESCE(p.discount_pct, 0)
            ELSE CAST(d.discount_pct AS REAL) END                     AS discount_pct,
       NULLIF(d.promo_id, '')                                         AS promo_id,
       d.order_status,
       CAST(d.shipping_cost AS REAL)                                  AS shipping_cost
FROM deduped d
LEFT JOIN promotions p ON p.promo_id = d.promo_id
WHERE d.rn = 1;

-- C. Fact table with the money columns. Definitions are in the README.
--    Assumption: 40% of returned stock cannot be resold, so 40% of its cost is written off.
DROP TABLE IF EXISTS fact_sales;
CREATE TABLE fact_sales AS
WITH base AS (
    SELECT s.*, pc.unit_cost, c.channel_fee_rate,
           CASE WHEN s.order_date < '2025-04-01' THEN 'FY25' ELSE 'FY26' END AS fiscal_year,
           SUBSTR(s.order_date,1,7) || '-01'                                AS month_start,
           CASE WHEN s.store_id IS NOT NULL THEN st.rep_id ELSE r.rep_id END AS rep_id,
           s.quantity * s.unit_mrp                                          AS gross,
           s.quantity * s.unit_mrp * s.discount_pct                         AS disc
    FROM sales_clean s
    JOIN product_costs pc ON pc.sku = s.sku AND s.order_date BETWEEN pc.effective_from AND pc.effective_to
    JOIN channels c       ON c.channel_name = s.channel_name
    LEFT JOIN stores st   ON st.store_id = s.store_id
    LEFT JOIN sales_reps r ON r.region = s.region
         AND r.team = CASE WHEN s.channel_name = 'Own Website' THEN 'Website'
                           WHEN s.channel_name LIKE 'Marketplace%' THEN 'Marketplace' END
), money AS (
    SELECT *,
           ROUND(CASE WHEN order_status = 'Cancelled' THEN 0 ELSE gross END, 2)          AS gross_sales,
           ROUND(CASE WHEN order_status = 'Cancelled' THEN 0 ELSE disc END, 2)           AS discount_amount,
           ROUND(CASE WHEN order_status = 'Returned'  THEN gross - disc ELSE 0 END, 2)   AS returns_amount,
           ROUND(CASE WHEN order_status = 'Delivered' THEN gross - disc ELSE 0 END, 2)   AS net_revenue,
           ROUND(CASE WHEN order_status = 'Delivered' THEN quantity*unit_cost ELSE 0 END, 2)     AS product_cost,
           ROUND(CASE WHEN order_status = 'Returned'  THEN quantity*unit_cost*0.4 ELSE 0 END, 2) AS return_writeoff
    FROM base
)
SELECT order_line_id, order_id, order_date, month_start, fiscal_year, customer_id, sku, channel_name, store_id, region, rep_id,
       promo_id, order_status, quantity, unit_mrp, discount_pct, gross_sales, discount_amount, returns_amount, net_revenue,
       product_cost, return_writeoff, ROUND(net_revenue*channel_fee_rate,2) AS channel_fee, shipping_cost,
       ROUND(net_revenue - product_cost - return_writeoff - ROUND(net_revenue*channel_fee_rate,2) - shipping_cost, 2) AS contribution_margin
FROM money;

-- D. Checks: the last three columns should all be 0
SELECT COUNT(*) AS fact_rows, COUNT(DISTINCT order_id) AS orders, MIN(order_date) AS first_day, MAX(order_date) AS last_day,
       COUNT(*) - COUNT(DISTINCT order_line_id) AS duplicates_left,
       SUM(rep_id IS NULL)                      AS lines_without_rep,
       ROUND(SUM(gross_sales - discount_amount - returns_amount - net_revenue),0) AS revenue_mismatch
FROM fact_sales;
