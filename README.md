# Wayfair Online Store: Sales Review (2024-2025)

Sales analysis for 2024-2025 using Python (pandas, matplotlib) for data cleaning and a Power BI report for executive reporting and return-risk analysis.

## Executive Summary (2024-2025)

| Metric | Value |
| :--- | :--- |
| Total Revenue | $1,881,974 ($1.88M) |
| YoY Revenue Growth | +21.2% ($850,786 in 2024 to $1,031,188 in 2025) |
| Total Unique Orders | 9,207 (3,867 completed in 2024 to 4,589 in 2025) |
| Average Order Value (AOV) | $222.56 ($220 in 2024 to $225 in 2025) |
| Overall Return Rate | 4.42% (407 returned orders) |
| Overall Cancel Rate | 3.74% (344 canceled orders) |

## Workflow

### 1. Data Cleaning & Prep (Python)
- Removed 38 duplicate order rows from orders.csv (9,245 raw rows down to 9,207 unique orders).
- Fixed inconsistent spacing and capitalization in product category names.
- Filled in 199 missing unit_price values using list_price from products.csv (adjusted by 1.05x for 2025 orders).
- Calculated net revenue as (unit_price * quantity - discount_amount) for completed orders only, excluding shipping fees.

### 2. Reporting (Power BI)
Built a Power BI report covering:
1. Executive Overview (YoY revenue, orders, AOV, return/cancel rates)
2. Category Performance (revenue and top 10 products)
3. Seasonality & Category Mix (monthly revenue share by category)
4. Return Risk Diagnostics (Furniture return-rate breakdown by product)
5. Executive Summary & Recommendations

## Key Findings

1. Growth was mostly volume-driven, plus a 5% price increase: Completed orders grew 18.7% (3,867 to 4,589) and units sold grew 16.4%, while AOV edged up from $220 to $225. About $50K of the $180K YoY revenue gain came from the Jan 2025 price increase. All 8 categories grew, led by Storage (+40.8%) and slowest in Outdoor (+11.4%).
2. Clear seasonal peaks: November is the biggest month in both years ($101K in 2024, $130K in 2025), while December 2025 only grew 5.1%. Outdoor peaks in summer (29.7% of June revenue vs. 3.2% in November), while Decor peaks at year-end (21.6% of November and 24.0% of December revenue).
3. Furniture brings the most revenue, but also the highest return risk: Furniture leads in revenue ($323K, 17% of total) and AOV ($376.28), but has an 11.72% return rate—around 2.3x to 2.9x higher than every other category (3.99% to 5.06%). All 12 Furniture items have high return rates (7.69% to 19.75%), led by Stoneware Bar Stool (19.75%), Linen Loveseat (14.00%), Nordic Storage Bench (13.48%), and Modern Writing Desk (13.40%).

## Recommendations

1. Address Furniture returns before scaling volume: Start tracking return reasons (not included in the current data) and review Stoneware Bar Stool, Linen Loveseat, and Modern Writing Desk first. Bringing Furniture's return rate down to Bedding's 5.06% would have prevented about 67 returned orders.
2. Match inventory and marketing to seasonal demand: Stock up on Outdoor from April to August (20%-30% of revenue) and shift focus to Decor for November-December. Protect November's peak and look into why December growth slowed to 5.1%.

## Power BI Dashboard

![Executive Overview](Page1_Overview.png)
![Category Performance](Page2_categories.png)
![Seasonality & Category Mix](Page3_seasonality.png)
![Return Risk Diagnostics](Page4_Returns.png)
![Executive Summary](Page5_Summary.png)

## Python Exploratory Charts

![Monthly Revenue 2024 vs 2025](01_monthly_revenue_2024_vs_2025.png)
![Revenue by Category](02_revenue_by_category.png)
![Return Rate by Category](03_return_rate_by_category.png)

## Files

- `wayfair\_analysis.py` - Python script for data cleaning, KPIs, and charts
- `cleaned_wayfair_sales.csv` - Cleaned dataset exported from Python
- `ecommerce_wayfair.pbix` - Power BI dashboard file
- `ecommerce_wayfair.pdf` - Power BI report ([View PDF](ecommerce_wayfair.pdf))
