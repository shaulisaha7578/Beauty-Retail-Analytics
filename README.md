# Beauty Retail Sales Operations & Revenue Analytics

A skincare and makeup brand sells through its own website, two marketplaces and 15 retail stores. Revenue is growing, but profit is not keeping up. This project finds out why and recommends what to fix.

> **The data is synthetic.** I used a computer-generated dataset (`scripts/generate_data.py`), and problems were built into it on purpose to practise finding them. No real company, customer or employee is shown. The channel fees and return assumptions are illustrative, not published rates.

**Tools:** SQL (SQLite), Excel, Power BI. Python is used only to generate and load the data.

## Key findings (FY26 vs FY25)

| | FY25 | FY26 | Change |
|---|---|---|---|
| Net revenue | ₹176.3 lakh | ₹199.6 lakh | +13.2% |
| Contribution margin | ₹82.6 lakh | ₹84.2 lakh | +1.9% |
| Contribution margin % | 46.9% | 42.2% | -4.7 pts |

1. **Growth is coming from the least profitable channel.** Marketplace B grew 64% but earns a 22.6% margin, against 52.6% on the own website. Channel mix explains about 2.0 of the 4.7 points lost. The other 2.7 points come from lower margins inside each channel.
2. **Supplier costs rose with no price change.** Serum and sunscreen margins fell by more than 8 points after July 2025, costing about ₹4.5 lakh in nine months.
3. **40% deals earned almost nothing.** Two Marketplace B deals made 1.6% and 0.9% margin and did not clearly raise sales volume.
4. **One rep hit target by discounting.** Sanjay Reddy reached 101% of target with 16.5% discounts outside promotions. Other retail reps average about 1%.
5. **East is shrinking and expensive to serve.** Revenue fell 14.9%. Shipping takes 10.0% of revenue there, against 6.5% elsewhere.
6. **Foundation is returned too often.** About 1 in 4 units sold on marketplaces comes back.

## Recommendations

| Action | Size of the leak in FY26 |
|---|---|
| Renegotiate serum and sunscreen costs, or test a small price rise | ₹4.5 lakh |
| Require approval for discounts above 10% with no promo code | ₹1.0 lakh |
| Stop 40% deals on Marketplace B | ₹1.0 lakh |
| Set a minimum order value or use a local courier in East | ₹0.7 lakh |
| Add shade guides to foundation listings on marketplaces | ₹0.5 lakh |

These are rough upper limits, not guaranteed savings. The method is in `sql/03_analysis.sql`, Q14.

## Data

About 61,000 order lines from 34,000 orders, 12,000 customers, 40 products, 4 channels, 15 stores, 16 sales reps and 12 promotions, from April 2024 to March 2026.

The raw extract was messy and was cleaned in SQL (`sql/02_clean.sql`): 650 duplicate rows, 60 test orders, two date formats, inconsistent SKU codes and region names, and 2,278 blank discounts.

**Definitions**
- **Net revenue** = gross sales - discounts - returned sales. Cancelled orders are excluded.
- **Contribution margin** = net revenue - product cost - return write-off - channel fees - shipping. It excludes marketing, salaries and overheads.
- **Assumptions:** 40% of returned stock is written off. Channel fees are 3% (website), 18% (Marketplace A), 26% (Marketplace B) and 12% (stores).

## What is in this project

| Path | Contents |
|---|---|
| `beauty_sales.db` | Loaded database. Open it with DB Browser for SQLite |
| `sql/` | Schema, cleaning, and 14 business questions |
| `docs/sql_results.md` | Output of every query |
| `excel/Beauty_Sales_Analysis.xlsx` | Summary, margin waterfall, SKU watchlist, target vs actual, promotions |
| `powerbi/` | Measures, theme, build guide and layout previews |
| `data/raw/`, `data/powerbi/` | Raw extract, and clean tables for Power BI |
| `scripts/` | Data generation and rebuild scripts |

To rebuild from scratch: `pip install pandas numpy xlsxwriter matplotlib`, then run `generate_data.py`, `run_sql.py`, `build_excel.py` and `make_previews.py` from the project root, for example `python scripts/run_sql.py`.

## Limitations
- The findings reflect patterns placed in synthetic data, so they show method, not real market behaviour.
- The deal comparison uses the 28 days before each deal. It does not prove cause, and for the January deal that window overlaps another promotion.
