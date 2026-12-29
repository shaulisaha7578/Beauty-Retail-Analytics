# Power BI build guide

Power BI Desktop is a free Windows app. The three `preview_page*.png` images show the layout to aim for. They were drawn in Python from the same data, so **use screenshots of your own dashboard in your portfolio, not these previews**.

## 1. Load the data
1. Home > Get data > Text/CSV. Load all 8 files from `data/powerbi/`.
2. In Power Query, check the types: `order_date`, `month_start`, `start_date` and `end_date` are **Date**; amounts are **Decimal number**. Orders with no promo code use `NONE`, and online orders use the store `ONLINE`.
3. Close & Apply. Then View > Themes > Browse for themes > `theme.json`.

## 2. Build the model
Create the `dim_date` table from `measures.dax`. Select it, choose Table tools > Mark as date table > `Date`. Sort the `Month` column by `Month Sort`.

In Model view, **delete any relationships Power BI created by itself**, then create these. All are one-to-many with single direction, from the dimension to the fact table.

| From (one side) | To (many side) |
|---|---|
| dim_date[Date] | fact_sales[order_date] |
| dim_product[sku] | fact_sales[sku] |
| dim_channel[channel_name] | fact_sales[channel_name] |
| dim_rep[rep_id] | fact_sales[rep_id] |
| dim_customer[customer_id] | fact_sales[customer_id] |
| dim_store[store_id] | fact_sales[store_id] |
| dim_promotion[promo_id] | fact_sales[promo_id] |
| dim_date[Date] | fact_targets[month_start] |
| dim_rep[rep_id] | fact_targets[rep_id] |

Always take **region from `dim_rep`**, because it filters both sales and targets.

## 3. Add the measures
Create the measures in `measures.dax` one at a time. Format the % measures as percentages with 1 decimal. Create the `waterfall_steps` table and sort `Step` by `Sort`.

**Check before building visuals.** With Fiscal Year = FY26 you should see:

| Measure | Expected |
|---|---|
| Net Revenue | ₹1,99,57,056 (about 199.6 lakh) |
| Contribution Margin | ₹84,17,603 (about 84.2 lakh) |
| CM % | 42.2% |
| Revenue Growth % | 13.2% |
| Attainment % | 92.4% |

If a number is different, check the relationships first.

## 4. Build three pages
Put slicers for Fiscal Year, `dim_channel[channel_name]` and `dim_rep[region]` at the top of every page. Use View > Sync slicers. Set Fiscal Year to FY26.

**Page 1: Overview**
- Cards: Net Revenue, Revenue Growth %, CM %, CM Change (pts), Attainment %
- Column chart: Net Revenue by Month
- Bar chart: CM % by channel
- Clustered bar: Net Revenue and Net Revenue LY by region

**Page 2: Margin leakage**
- Waterfall: category `waterfall_steps[Step]`, value `Waterfall Value`. The automatic total bar is the contribution margin.
- Bar chart: CM % by promotion name ("No promotion" is your comparison bar)
- Matrix: sub-category by channel, showing CM %, with a background colour scale

**Page 3: Needs attention**
- Product table: Net Revenue, CM %, CM Change (pts), Return Rate %. Add red formatting for Return Rate above 10%.
- Rep table: Target, Net Revenue, Attainment %, Non-Promo Discount %. Add red formatting for discount above 10%.
- Text box: your three recommendations, in your own words

## 5. Publish
Save as `Beauty_Retail_Dashboard.pbix`. Add screenshots of each page to the README. "Publish to web" needs a work or school account and an admin who allows it, so if you can't use it, share the .pbix, the screenshots and a 2-minute screen recording.
