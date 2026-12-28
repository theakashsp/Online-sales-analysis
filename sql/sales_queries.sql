-- ============================================================================
-- Online Sales Analysis - Analytical SQL Queries (DuckDB / Standard SQL)
-- Dataset columns:
--   "Transaction ID", "Date", "Product Category", "Product Name",
--   "Units Sold", "Unit Price", "Total Revenue", "Region", "Payment Method"
-- ============================================================================

-- 1. Executive KPI Summary
SELECT
    COUNT(DISTINCT "Transaction ID") AS total_orders,
    SUM("Units Sold") AS total_units_sold,
    ROUND(SUM("Total Revenue"), 2) AS total_revenue,
    ROUND(AVG("Total Revenue"), 2) AS avg_order_value,
    ROUND(AVG("Unit Price"), 2) AS avg_unit_price,
    MIN("Date") AS first_order_date,
    MAX("Date") AS last_order_date
FROM sales;

-- 2. Revenue & Volume by Product Category
SELECT
    "Product Category" AS category,
    COUNT(*) AS orders,
    SUM("Units Sold") AS units_sold,
    ROUND(SUM("Total Revenue"), 2) AS total_revenue,
    ROUND(100.0 * SUM("Total Revenue") / SUM(SUM("Total Revenue")) OVER (), 2) AS revenue_share_pct,
    ROUND(AVG("Total Revenue"), 2) AS avg_order_value
FROM sales
GROUP BY "Product Category"
ORDER BY total_revenue DESC;

-- 3. Regional Performance Breakdown
SELECT
    "Region" AS region,
    COUNT(*) AS orders,
    SUM("Units Sold") AS units_sold,
    ROUND(SUM("Total Revenue"), 2) AS total_revenue,
    ROUND(100.0 * SUM("Total Revenue") / SUM(SUM("Total Revenue")) OVER (), 2) AS revenue_share_pct,
    ROUND(AVG("Total Revenue"), 2) AS avg_order_value
FROM sales
GROUP BY "Region"
ORDER BY total_revenue DESC;

-- 4. Payment Method Breakdown
SELECT
    "Payment Method" AS payment_method,
    COUNT(*) AS orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS order_share_pct,
    SUM("Units Sold") AS units_sold,
    ROUND(SUM("Total Revenue"), 2) AS total_revenue
FROM sales
GROUP BY "Payment Method"
ORDER BY orders DESC;

-- 5. Monthly Sales & Order Trends
SELECT
    STRFTIME(CAST("Date" AS DATE), '%Y-%m') AS year_month,
    COUNT(*) AS orders,
    SUM("Units Sold") AS units_sold,
    ROUND(SUM("Total Revenue"), 2) AS total_revenue,
    ROUND(AVG("Total Revenue"), 2) AS avg_order_value
FROM sales
GROUP BY year_month
ORDER BY year_month ASC;

-- 6. Top 10 Products by Total Revenue
SELECT
    "Product Name" AS product_name,
    "Product Category" AS category,
    SUM("Units Sold") AS units_sold,
    ROUND(SUM("Total Revenue"), 2) AS total_revenue
FROM sales
GROUP BY "Product Name", "Product Category"
ORDER BY total_revenue DESC
LIMIT 10;
