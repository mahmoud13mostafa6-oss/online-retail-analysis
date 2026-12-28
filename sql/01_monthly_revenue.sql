-- Q1: How much did the shop sell each month?
-- Revenue = quantity x unit price, summed per month. An "order" here is one invoice.
-- Note: the last month (2011-12) only has data up to 9 December.
SELECT
    strftime('%Y-%m', invoice_date)        AS month,
    COUNT(DISTINCT invoice_no)             AS orders,
    ROUND(SUM(revenue), 2)                 AS revenue,
    ROUND(SUM(revenue) / COUNT(DISTINCT invoice_no), 2) AS avg_order_value
FROM sales
GROUP BY month
ORDER BY month;
