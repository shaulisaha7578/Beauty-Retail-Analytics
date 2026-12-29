-- 03_analysis.sql : 14 business questions, easier to harder
-- CM = contribution margin. Amounts are in rupees; lakh = 100,000.

-- Q1. How did the business do each year?
SELECT fiscal_year, COUNT(DISTINCT CASE WHEN order_status <> 'Cancelled' THEN order_id END) AS orders,
       ROUND(SUM(gross_sales)/1e5,1) AS gross_lakh, ROUND(SUM(net_revenue)/1e5,1) AS net_revenue_lakh,
       ROUND(SUM(contribution_margin)/1e5,1) AS cm_lakh,
       ROUND(100.0*SUM(contribution_margin)/SUM(net_revenue),1) AS cm_pct
FROM fact_sales GROUP BY fiscal_year;

-- Q2. Which channels drive revenue, and which are profitable?
SELECT fiscal_year, channel_name, ROUND(SUM(net_revenue)/1e5,1) AS net_revenue_lakh,
       ROUND(100.0*SUM(net_revenue)/SUM(SUM(net_revenue)) OVER (PARTITION BY fiscal_year),1) AS revenue_share_pct,
       ROUND(SUM(contribution_margin)/1e5,1) AS cm_lakh,
       ROUND(100.0*SUM(contribution_margin)/SUM(net_revenue),1) AS cm_pct
FROM fact_sales GROUP BY fiscal_year, channel_name ORDER BY fiscal_year, net_revenue_lakh DESC;

-- Q3. Where does the money go between gross sales and margin? (each item as % of gross sales)
SELECT fiscal_year,
       ROUND(100.0*SUM(discount_amount)/SUM(gross_sales),1) AS discount_pct,
       ROUND(100.0*SUM(returns_amount)/SUM(gross_sales),1)  AS returns_pct,
       ROUND(100.0*SUM(product_cost)/SUM(gross_sales),1)    AS product_cost_pct,
       ROUND(100.0*SUM(return_writeoff)/SUM(gross_sales),1) AS writeoff_pct,
       ROUND(100.0*SUM(channel_fee)/SUM(gross_sales),1)     AS channel_fee_pct,
       ROUND(100.0*SUM(shipping_cost)/SUM(gross_sales),1)   AS shipping_pct,
       ROUND(100.0*SUM(contribution_margin)/SUM(gross_sales),1) AS cm_pct_of_gross
FROM fact_sales GROUP BY fiscal_year;

-- Q4. Which regions are growing or shrinking?
SELECT region,
       ROUND(SUM(CASE WHEN fiscal_year='FY25' THEN net_revenue ELSE 0 END)/1e5,1) AS fy25_lakh,
       ROUND(SUM(CASE WHEN fiscal_year='FY26' THEN net_revenue ELSE 0 END)/1e5,1) AS fy26_lakh,
       ROUND(100.0*SUM(CASE WHEN fiscal_year='FY26' THEN net_revenue ELSE 0 END)
                  /SUM(CASE WHEN fiscal_year='FY25' THEN net_revenue ELSE 0 END)-100,1) AS growth_pct,
       ROUND(100.0*SUM(CASE WHEN fiscal_year='FY26' THEN contribution_margin ELSE 0 END)
                  /SUM(CASE WHEN fiscal_year='FY26' THEN net_revenue ELSE 0 END),1) AS fy26_cm_pct,
       ROUND(100.0*SUM(CASE WHEN fiscal_year='FY26' THEN shipping_cost ELSE 0 END)
                  /SUM(CASE WHEN fiscal_year='FY26' THEN net_revenue ELSE 0 END),1) AS fy26_shipping_pct
FROM fact_sales GROUP BY region ORDER BY growth_pct;

-- Q5. Which sub-categories lost margin year on year?
WITH m AS (SELECT p.sub_category, f.fiscal_year, SUM(f.net_revenue) rev, SUM(f.contribution_margin) cm, SUM(f.product_cost) pc
           FROM fact_sales f JOIN products p USING (sku) GROUP BY 1,2)
SELECT a.sub_category, ROUND(b.rev/1e5,1) AS fy26_revenue_lakh,
       ROUND(100*a.cm/a.rev,1) AS fy25_cm_pct, ROUND(100*b.cm/b.rev,1) AS fy26_cm_pct,
       ROUND(100*b.cm/b.rev-100*a.cm/a.rev,1) AS change_pts,
       ROUND(100*b.pc/b.rev-100*a.pc/a.rev,1) AS product_cost_change_pts
FROM m a JOIN m b ON a.sub_category=b.sub_category AND a.fiscal_year='FY25' AND b.fiscal_year='FY26'
ORDER BY change_pts;

-- Q6. What did the July 2025 supplier cost increase on serums and sunscreen cost us?
SELECT p.sub_category, ROUND(SUM(f.quantity*(new.unit_cost-old.unit_cost))/1e5,2) AS extra_cost_lakh
FROM fact_sales f JOIN products p USING (sku)
JOIN product_costs old ON old.sku=f.sku AND old.effective_to='2025-06-30'
JOIN product_costs new ON new.sku=f.sku AND new.effective_from='2025-07-01'
WHERE f.order_date>='2025-07-01' AND f.order_status='Delivered'
GROUP BY p.sub_category;

-- Q7. Which products have a return problem? (FY26, share of shipped units returned)
SELECT p.sku, p.product_name,
       ROUND(100.0*SUM(CASE WHEN f.order_status='Returned' THEN f.quantity ELSE 0 END)/SUM(f.quantity),1) AS return_rate_pct,
       ROUND(100.0*SUM(CASE WHEN f.order_status='Returned' AND f.channel_name LIKE 'Market%' THEN f.quantity ELSE 0 END)
                  /SUM(CASE WHEN f.channel_name LIKE 'Market%' THEN f.quantity END),1) AS marketplace_return_pct,
       ROUND(SUM(f.returns_amount)/1e5,2) AS returned_sales_lakh
FROM fact_sales f JOIN products p USING (sku)
WHERE f.fiscal_year='FY26' AND f.order_status<>'Cancelled'
GROUP BY p.sku ORDER BY return_rate_pct DESC LIMIT 8;

-- Q8. Which promotions made money?
SELECT pr.promo_id, pr.promo_name, pr.discount_pct AS discount, ROUND(SUM(f.net_revenue)/1e5,1) AS net_revenue_lakh,
       ROUND(SUM(f.contribution_margin)/1e5,2) AS cm_lakh,
       ROUND(100.0*SUM(f.contribution_margin)/SUM(f.net_revenue),1) AS cm_pct
FROM fact_sales f JOIN promotions pr USING (promo_id)
GROUP BY pr.promo_id ORDER BY cm_pct;

-- Note: the 28 days before P11 partly overlap the Winter Care 2 promotion, so P08 is the cleaner comparison.
-- Q9. Did the 40% Marketplace B deals bring extra volume? (Marketplace B units per day, deal vs 28 days before)
SELECT pr.promo_id, pr.promo_name,
       ROUND(1.0*SUM(CASE WHEN f.order_date BETWEEN pr.start_date AND pr.end_date THEN f.quantity ELSE 0 END)
             /(JULIANDAY(pr.end_date)-JULIANDAY(pr.start_date)+1),1) AS units_per_day_in_deal,
       ROUND(SUM(CASE WHEN f.order_date < pr.start_date THEN f.quantity ELSE 0 END)/28.0,1) AS units_per_day_before,
       ROUND(SUM(CASE WHEN f.order_date BETWEEN pr.start_date AND pr.end_date THEN f.contribution_margin ELSE 0 END)
             /(JULIANDAY(pr.end_date)-JULIANDAY(pr.start_date)+1),0) AS cm_per_day_in_deal,
       ROUND(SUM(CASE WHEN f.order_date < pr.start_date THEN f.contribution_margin ELSE 0 END)/28.0,0) AS cm_per_day_before
FROM promotions pr JOIN fact_sales f ON f.channel_name=pr.applies_to
     AND f.order_date BETWEEN DATE(pr.start_date,'-28 days') AND pr.end_date
WHERE pr.promo_id IN ('P08','P11') AND f.order_status<>'Cancelled'
GROUP BY pr.promo_id;

-- Q10. Who hit target in FY26, and how much did they discount without a promo code?
WITH a AS (SELECT rep_id, SUM(net_revenue) rev, SUM(contribution_margin) cm,
                  SUM(CASE WHEN promo_id IS NULL THEN discount_amount ELSE 0 END) d,
                  SUM(CASE WHEN promo_id IS NULL THEN gross_sales ELSE 0 END) g
           FROM fact_sales WHERE fiscal_year='FY26' GROUP BY rep_id),
     t AS (SELECT rep_id, SUM(target_net_revenue) tgt FROM targets WHERE month_start>='2025-04-01' GROUP BY rep_id)
SELECT r.rep_name, r.region, r.team, ROUND(a.rev/1e5,1) AS actual_lakh, ROUND(t.tgt/1e5,1) AS target_lakh,
       ROUND(100.0*a.rev/t.tgt,1) AS attainment_pct, ROUND(100.0*a.d/a.g,1) AS non_promo_discount_pct,
       ROUND(100.0*a.cm/a.rev,1) AS cm_pct, RANK() OVER (ORDER BY a.rev/t.tgt DESC) AS attainment_rank
FROM a JOIN t USING (rep_id) JOIN sales_reps r USING (rep_id) ORDER BY attainment_rank;

-- Q11. Which SKU and channel combinations made the thinnest margin in FY26? (below 15%)
SELECT f.channel_name, p.sku, p.product_name, p.mrp, ROUND(SUM(f.net_revenue),0) AS net_revenue,
       ROUND(SUM(f.contribution_margin),0) AS cm, ROUND(100.0*SUM(f.contribution_margin)/SUM(f.net_revenue),1) AS cm_pct
FROM fact_sales f JOIN products p USING (sku) WHERE f.fiscal_year='FY26'
GROUP BY f.channel_name, p.sku HAVING cm_pct < 15 ORDER BY cm_pct;

-- Q12. Monthly trend with month-on-month growth and a 3-month average
WITH m AS (SELECT month_start, SUM(net_revenue) rev, SUM(contribution_margin) cm FROM fact_sales GROUP BY month_start)
SELECT SUBSTR(month_start,1,7) AS month, ROUND(rev/1e5,1) AS net_revenue_lakh,
       ROUND(100.0*rev/LAG(rev) OVER (ORDER BY month_start)-100,1) AS mom_growth_pct,
       ROUND(AVG(rev) OVER (ORDER BY month_start ROWS 2 PRECEDING)/1e5,1) AS three_month_avg_lakh,
       ROUND(100.0*cm/rev,1) AS cm_pct
FROM m ORDER BY month_start;

-- Q13. Why did margin % fall? Channel mix (selling more through costly channels) vs lower margin inside each channel
WITH c AS (SELECT channel_name, fiscal_year, SUM(contribution_margin)/SUM(net_revenue) AS cm_rate,
                  SUM(net_revenue)/SUM(SUM(net_revenue)) OVER (PARTITION BY fiscal_year) AS share
           FROM fact_sales GROUP BY channel_name, fiscal_year)
SELECT ROUND(100*SUM((b.share-a.share)*a.cm_rate),2)   AS channel_mix_effect_pts,
       ROUND(100*SUM(b.share*(b.cm_rate-a.cm_rate)),2) AS within_channel_effect_pts,
       ROUND(100*SUM(b.share*b.cm_rate-a.share*a.cm_rate),2) AS total_change_pts
FROM c a JOIN c b ON a.channel_name=b.channel_name AND a.fiscal_year='FY25' AND b.fiscal_year='FY26';

-- Q14. How big is each margin leak in FY26? (rough sizing, assumptions in each label)
WITH f AS (SELECT * FROM fact_sales WHERE fiscal_year='FY26'),
 retail AS (SELECT SUM(discount_amount)/SUM(gross_sales) AS peer_rate FROM f
            WHERE store_id IS NOT NULL AND promo_id IS NULL AND rep_id<>'R08'),
 ship AS (SELECT SUM(shipping_cost)/SUM(net_revenue) AS other_rate FROM f WHERE region<>'East')
SELECT 'Supplier cost increase on serums and sunscreen (Jul-Mar)' AS leak, ROUND(SUM(f.quantity*(n.unit_cost-o.unit_cost))/1e5,2) AS lakh
  FROM f JOIN product_costs o ON o.sku=f.sku AND o.effective_to='2025-06-30'
         JOIN product_costs n ON n.sku=f.sku AND n.effective_from='2025-07-01'
  WHERE f.order_date>='2025-07-01' AND f.order_status='Delivered'
UNION ALL
SELECT 'Sanjay Reddy: discount above the other retail reps'' rate, after 12% channel fee',
       ROUND((SUM(discount_amount)-SUM(gross_sales)*(SELECT peer_rate FROM retail))*0.88/1e5,2) FROM f WHERE rep_id='R08' AND promo_id IS NULL
UNION ALL
SELECT 'Two 40% Marketplace B deals: margin below the prior 28-day daily rate',
       ROUND(SUM(x.shortfall)/1e5,2) FROM (
         SELECT (JULIANDAY(p.end_date)-JULIANDAY(p.start_date)+1)
                *SUM(CASE WHEN s.order_date<p.start_date THEN s.contribution_margin ELSE 0 END)/28.0
                -SUM(CASE WHEN s.order_date>=p.start_date THEN s.contribution_margin ELSE 0 END) AS shortfall
         FROM promotions p JOIN fact_sales s ON s.channel_name=p.applies_to
              AND s.order_date BETWEEN DATE(p.start_date,'-28 days') AND p.end_date
         WHERE p.promo_id IN ('P08','P11') GROUP BY p.promo_id) x
UNION ALL
SELECT 'East: shipping cost above the other regions'' share of revenue',
       ROUND((SUM(shipping_cost)-SUM(net_revenue)*(SELECT other_rate FROM ship))/1e5,2) FROM f WHERE region='East'
UNION ALL
SELECT 'Foundation returns on marketplaces: stock written off plus shipping',
       ROUND(SUM(f.return_writeoff+f.shipping_cost)/1e5,2) FROM f JOIN products p USING (sku)
  WHERE p.sub_category='Foundation' AND f.order_status='Returned' AND f.channel_name LIKE 'Marketplace%';
