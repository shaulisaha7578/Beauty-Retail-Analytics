# SQL results

Output of `sql/02_clean.sql` and `sql/03_analysis.sql`. Synthetic data.


## 02_clean.sql


**A. What is wrong with the raw data?**

| raw_rows | duplicate_rows | test_rows | dd_mm_yyyy_dates | badly_formatted_skus | nonstandard_regions | blank_discounts |
|---|---|---|---|---|---|---|
| 61735 | 650 | 60 | 11026 | 5413 | 4848 | 2278 |


**D. Checks: the last three columns should all be 0**

| fact_rows | orders | first_day | last_day | duplicates_left | lines_without_rep | revenue_mismatch |
|---|---|---|---|---|---|---|
| 61025 | 34000 | 2024-04-01 | 2026-03-31 | 0 | 0 | 0.0 |


## 03_analysis.sql


**Q1. How did the business do each year?**

| fiscal_year | orders | gross_lakh | net_revenue_lakh | cm_lakh | cm_pct |
|---|---|---|---|---|---|
| FY25 | 15376 | 196.2 | 176.3 | 82.6 | 46.9 |
| FY26 | 17866 | 227.9 | 199.6 | 84.2 | 42.2 |


**Q2. Which channels drive revenue, and which are profitable?**

| fiscal_year | channel_name | net_revenue_lakh | revenue_share_pct | cm_lakh | cm_pct |
|---|---|---|---|---|---|
| FY25 | Retail Stores | 56.2 | 31.9 | 30.4 | 54.1 |
| FY25 | Own Website | 55.6 | 31.5 | 30.4 | 54.7 |
| FY25 | Marketplace A | 39.7 | 22.5 | 15.1 | 38.2 |
| FY25 | Marketplace B | 24.8 | 14.1 | 6.7 | 26.9 |
| FY26 | Retail Stores | 57.1 | 28.6 | 29.4 | 51.5 |
| FY26 | Own Website | 54.1 | 27.1 | 28.4 | 52.6 |
| FY26 | Marketplace A | 47.8 | 23.9 | 17.1 | 35.9 |
| FY26 | Marketplace B | 40.6 | 20.3 | 9.2 | 22.6 |


**Q3. Where does the money go between gross sales and margin? (each item as % of gross sales)**

| fiscal_year | discount_pct | returns_pct | product_cost_pct | writeoff_pct | channel_fee_pct | shipping_pct | cm_pct_of_gross |
|---|---|---|---|---|---|---|---|
| FY25 | 5.9 | 4.2 | 30.1 | 0.6 | 11.2 | 5.9 | 42.1 |
| FY26 | 7.7 | 4.7 | 31.8 | 0.7 | 12.1 | 6.0 | 36.9 |


**Q4. Which regions are growing or shrinking?**

| region | fy25_lakh | fy26_lakh | growth_pct | fy26_cm_pct | fy26_shipping_pct |
|---|---|---|---|---|---|
| East | 24.9 | 21.2 | -14.9 | 39.8 | 10.0 |
| North | 56.5 | 66.3 | 17.3 | 42.9 | 6.5 |
| West | 44.8 | 52.8 | 17.7 | 42.6 | 6.5 |
| South | 50.1 | 59.4 | 18.5 | 41.9 | 6.5 |


**Q5. Which sub-categories lost margin year on year?**

| sub_category | fy26_revenue_lakh | fy25_cm_pct | fy26_cm_pct | change_pts | product_cost_change_pts |
|---|---|---|---|---|---|
| Sunscreen | 28.3 | 43.1 | 34.2 | -8.8 | 7.1 |
| Serum | 46.4 | 50.7 | 42.5 | -8.3 | 6.4 |
| Tools | 14.8 | 39.9 | 36.3 | -3.6 | 1.2 |
| Mask | 14.8 | 45.3 | 42.2 | -3.1 | 0.7 |
| Foundation | 14.0 | 47.1 | 44.5 | -2.6 | 0.3 |
| Cleanser | 7.7 | 36.0 | 33.5 | -2.5 | 0.6 |
| Face | 17.8 | 48.0 | 45.6 | -2.4 | 0.6 |
| Lipstick | 29.7 | 51.4 | 49.2 | -2.2 | 0.6 |
| Eye | 11.4 | 45.6 | 43.7 | -1.9 | 0.4 |
| Moisturiser | 14.6 | 47.0 | 45.2 | -1.8 | 0.5 |


**Q6. What did the July 2025 supplier cost increase on serums and sunscreen cost us?**

| sub_category | extra_cost_lakh |
|---|---|
| Serum | 2.62 |
| Sunscreen | 1.85 |


**Q7. Which products have a return problem? (FY26, share of shipped units returned)**

| sku | product_name | return_rate_pct | marketplace_return_pct | returned_sales_lakh |
|---|---|---|---|---|
| BR-021 | Skin Tint Foundation | 17.6 | 25.9 | 0.41 |
| BR-023 | Serum Foundation | 15.9 | 24.9 | 1.36 |
| BR-022 | Matte Foundation | 15.5 | 25.4 | 0.82 |
| BR-033 | Compact Powder | 8.1 | 10.6 | 0.12 |
| BR-026 | Liquid Lipstick | 6.9 | 9.0 | 0.64 |
| BR-035 | Liquid Highlighter | 6.6 | 10.6 | 0.26 |
| BR-036 | Makeup Primer | 6.5 | 8.9 | 0.37 |
| BR-029 | Kajal | 6.4 | 8.2 | 0.18 |


**Q8. Which promotions made money?**

| promo_id | promo_name | discount | net_revenue_lakh | cm_lakh | cm_pct |
|---|---|---|---|---|---|
| P11 | Clearance Blast | 0.4 | 1.7 | 0.02 | 0.9 |
| P08 | Marketplace Mega Deal | 0.4 | 1.5 | 0.02 | 1.6 |
| P07 | Mid-Year Sale 2 | 0.2 | 2.6 | 0.79 | 30.2 |
| P09 | Festive Beauty Fest 2 | 0.25 | 9.8 | 3.03 | 30.9 |
| P02 | Mid-Year Sale | 0.2 | 2.0 | 0.66 | 33.7 |
| P12 | Valentine Edit 2 | 0.15 | 3.5 | 1.27 | 36.0 |
| P03 | Festive Beauty Fest | 0.25 | 8.6 | 3.14 | 36.5 |
| P10 | Winter Care 2 | 0.15 | 6.2 | 2.29 | 37.2 |
| P01 | Summer Glow | 0.15 | 3.5 | 1.45 | 41.7 |
| P04 | Winter Care | 0.15 | 5.4 | 2.24 | 41.9 |
| P05 | Valentine Edit | 0.15 | 3.1 | 1.32 | 42.2 |
| P06 | Summer Glow 2 | 0.15 | 4.3 | 1.81 | 42.2 |


**Q9. Did the 40% Marketplace B deals bring extra volume? (Marketplace B units per day, deal vs 28 days before)**

| promo_id | promo_name | units_per_day_in_deal | units_per_day_before | cm_per_day_in_deal | cm_per_day_before |
|---|---|---|---|---|---|
| P08 | Marketplace Mega Deal | 24.0 | 21.5 | 427.0 | 2443.0 |
| P11 | Clearance Blast | 27.1 | 28.0 | 330.0 | 3030.0 |


**Q10. Who hit target in FY26, and how much did they discount without a promo code?**

| rep_name | region | team | actual_lakh | target_lakh | attainment_pct | non_promo_discount_pct | cm_pct | attainment_rank |
|---|---|---|---|---|---|---|---|---|
| Sanjay Reddy | South | Retail | 7.4 | 7.3 | 101.1 | 16.5 | 46.2 | 1 |
| Neha Kapoor | North | Retail | 10.0 | 10.2 | 98.5 | 1.1 | 52.6 | 2 |
| Priya Nair | South | Website | 15.9 | 16.2 | 98.0 | 1.9 | 53.0 | 3 |
| Arjun Iyer | South | Marketplace | 26.9 | 28.2 | 95.6 | 6.8 | 30.5 | 4 |
| Nikhil Joshi | West | Retail | 7.3 | 7.7 | 94.6 | 1.3 | 52.0 | 5 |
| Karan Mehta | North | Marketplace | 29.0 | 31.0 | 93.4 | 6.8 | 30.1 | 6 |
| Divya Menon | South | Retail | 9.2 | 9.9 | 92.6 | 1.1 | 52.3 | 7 |
| Rohit Sinha | North | Retail | 8.8 | 9.5 | 92.6 | 1.1 | 52.1 | 8 |
| Aditi Rao | North | Website | 18.5 | 20.3 | 91.4 | 1.8 | 53.3 | 9 |
| Sneha Patil | West | Website | 14.1 | 15.5 | 90.5 | 2.1 | 52.8 | 10 |
| Pooja Desai | West | Retail | 8.0 | 8.8 | 90.3 | 1.0 | 52.0 | 11 |
| Imran Shaikh | West | Marketplace | 23.4 | 26.2 | 89.2 | 6.9 | 30.4 | 12 |
| Vikram Das | East | Marketplace | 9.1 | 10.3 | 88.3 | 7.0 | 25.2 | 13 |
| Ananya Ghosh | East | Website | 5.6 | 6.7 | 83.0 | 1.9 | 48.3 | 14 |
| Manish Jha | East | Retail | 2.2 | 2.8 | 80.9 | 0.9 | 52.8 | 15 |
| Ritika Sen | East | Retail | 4.3 | 5.5 | 78.3 | 1.1 | 52.7 | 16 |


**Q11. Which SKU and channel combinations made the thinnest margin in FY26? (below 15%)**

| channel_name | sku | product_name | mrp | net_revenue | cm | cm_pct |
|---|---|---|---|---|---|---|
| Marketplace B | BR-040 | Lash Curler | 299.0 | 46001.0 | 2773.0 | 6.0 |
| Marketplace B | BR-038 | Blending Sponge | 249.0 | 51219.0 | 3431.0 | 6.7 |
| Marketplace B | BR-014 | Foaming Face Wash | 249.0 | 48256.0 | 4182.0 | 8.7 |
| Marketplace B | BR-015 | Gentle Cleanser | 299.0 | 44641.0 | 4504.0 | 10.1 |
| Marketplace B | BR-006 | Daily Sunscreen SPF50 | 499.0 | 118263.0 | 12768.0 | 10.8 |
| Marketplace B | BR-029 | Kajal | 199.0 | 58128.0 | 6276.0 | 10.8 |
| Marketplace B | BR-017 | Micellar Water | 279.0 | 40957.0 | 4799.0 | 11.7 |
| Marketplace B | BR-019 | Sheet Mask Pack | 299.0 | 36358.0 | 5212.0 | 14.3 |
| Marketplace B | BR-007 | Matte Sunscreen SPF50 | 549.0 | 184409.0 | 26479.0 | 14.4 |


**Q12. Monthly trend with month-on-month growth and a 3-month average**

| month | net_revenue_lakh | mom_growth_pct | three_month_avg_lakh | cm_pct |
|---|---|---|---|---|
| 2024-04 | 12.4 |  | 12.4 | 50.0 |
| 2024-05 | 13.3 | 7.5 | 12.8 | 46.4 |
| 2024-06 | 12.5 | -5.8 | 12.7 | 48.8 |
| 2024-07 | 12.9 | 2.9 | 12.9 | 45.9 |
| 2024-08 | 14.9 | 15.8 | 13.5 | 48.5 |
| 2024-09 | 13.9 | -7.1 | 13.9 | 47.9 |
| 2024-10 | 19.5 | 40.7 | 16.1 | 43.7 |
| 2024-11 | 17.3 | -11.3 | 16.9 | 46.6 |
| 2024-12 | 15.8 | -8.4 | 17.6 | 45.4 |
| 2025-01 | 13.9 | -12.3 | 15.7 | 47.7 |
| 2025-02 | 15.0 | 7.8 | 14.9 | 46.3 |
| 2025-03 | 14.8 | -1.1 | 14.6 | 47.0 |
| 2025-04 | 13.7 | -7.4 | 14.5 | 46.4 |
| 2025-05 | 15.7 | 14.0 | 14.7 | 45.1 |
| 2025-06 | 14.3 | -8.8 | 14.6 | 46.8 |
| 2025-07 | 16.5 | 15.4 | 15.5 | 42.0 |
| 2025-08 | 16.1 | -2.6 | 15.6 | 42.5 |
| 2025-09 | 15.7 | -2.0 | 16.1 | 42.5 |
| 2025-10 | 22.8 | 45.2 | 18.2 | 37.6 |
| 2025-11 | 19.6 | -14.0 | 19.4 | 42.7 |
| 2025-12 | 18.3 | -6.9 | 20.2 | 40.6 |
| 2026-01 | 15.2 | -16.9 | 17.7 | 41.0 |
| 2026-02 | 15.8 | 4.3 | 16.4 | 40.7 |
| 2026-03 | 15.9 | 0.5 | 15.6 | 41.2 |


**Q13. Why did margin % fall? Channel mix (selling more through costly channels) vs lower margin inside each channel**

| channel_mix_effect_pts | within_channel_effect_pts | total_change_pts |
|---|---|---|
| -1.96 | -2.73 | -4.69 |


**Q14. How big is each margin leak in FY26? (rough sizing, assumptions in each label)**

| leak | lakh |
|---|---|
| Supplier cost increase on serums and sunscreen (Jul-Mar) | 4.47 |
| Sanjay Reddy: discount above the other retail reps' rate, after 12% channel fee | 1.04 |
| Two 40% Marketplace B deals: margin below the prior 28-day daily rate | 1.04 |
| East: shipping cost above the other regions' share of revenue | 0.73 |
| Foundation returns on marketplaces: stock written off plus shipping | 0.47 |
