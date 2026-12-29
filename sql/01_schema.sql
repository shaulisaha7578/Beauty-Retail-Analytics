-- 01_schema.sql : tables for the synthetic beauty retail database (SQLite)
-- Import data/raw/*.csv into these tables, or just open beauty_sales.db, which is already loaded.
DROP TABLE IF EXISTS sales_raw;   DROP TABLE IF EXISTS products;  DROP TABLE IF EXISTS product_costs;
DROP TABLE IF EXISTS channels;    DROP TABLE IF EXISTS stores;    DROP TABLE IF EXISTS sales_reps;
DROP TABLE IF EXISTS promotions;  DROP TABLE IF EXISTS customers; DROP TABLE IF EXISTS targets;

CREATE TABLE products      (sku TEXT PRIMARY KEY, product_name TEXT, category TEXT, sub_category TEXT, mrp REAL);
CREATE TABLE product_costs (sku TEXT, effective_from TEXT, effective_to TEXT, unit_cost REAL);
CREATE TABLE channels      (channel_id TEXT PRIMARY KEY, channel_name TEXT, channel_type TEXT, channel_fee_rate REAL);
CREATE TABLE stores        (store_id TEXT PRIMARY KEY, store_name TEXT, city TEXT, region TEXT, rep_id TEXT);
CREATE TABLE sales_reps    (rep_id TEXT PRIMARY KEY, rep_name TEXT, region TEXT, team TEXT);
CREATE TABLE promotions    (promo_id TEXT PRIMARY KEY, promo_name TEXT, start_date TEXT, end_date TEXT, discount_pct REAL, applies_to TEXT);
CREATE TABLE customers     (customer_id TEXT PRIMARY KEY, region TEXT, city TEXT, age_band TEXT, gender TEXT);
CREATE TABLE targets       (rep_id TEXT, month_start TEXT, target_net_revenue REAL);
-- the raw extract is loaded as text on purpose: it has mixed formats and blanks
CREATE TABLE sales_raw     (order_line_id TEXT, order_id TEXT, order_date TEXT, customer_id TEXT, sku TEXT, channel_name TEXT,
                            store_id TEXT, region TEXT, quantity TEXT, unit_mrp TEXT, discount_pct TEXT, promo_id TEXT,
                            order_status TEXT, shipping_cost TEXT);
