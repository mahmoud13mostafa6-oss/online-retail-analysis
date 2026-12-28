-- Q6: How much of the revenue sits in the biggest orders?
-- Ranks every invoice by value, then measures the share held by the top 1% and top 10%.
WITH invoices AS (
    SELECT invoice_no, SUM(revenue) AS revenue
    FROM sales
    GROUP BY invoice_no
),
ranked AS (
    SELECT
        revenue,
        ROW_NUMBER() OVER (ORDER BY revenue DESC) AS rank_no,
        COUNT(*)     OVER ()                      AS total_invoices
    FROM invoices
)
SELECT
    total_invoices,
    ROUND(SUM(revenue), 2)                                              AS total_revenue,
    ROUND(100.0 * SUM(CASE WHEN rank_no <= total_invoices * 0.01 THEN revenue ELSE 0 END) / SUM(revenue), 1) AS pct_revenue_top_1pct,
    ROUND(100.0 * SUM(CASE WHEN rank_no <= total_invoices * 0.10 THEN revenue ELSE 0 END) / SUM(revenue), 1) AS pct_revenue_top_10pct
FROM ranked;
