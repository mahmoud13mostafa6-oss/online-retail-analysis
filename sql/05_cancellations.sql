-- Q5: How much money gets cancelled, month by month?
-- Cancelled invoices start with "C" and are stored in their own table.
SELECT
    strftime('%Y-%m', c.invoice_date)      AS month,
    ROUND(-SUM(c.revenue), 2)              AS cancelled_value,
    COUNT(DISTINCT c.invoice_no)           AS cancelled_invoices,
    ROUND(100.0 * -SUM(c.revenue) / s.revenue, 1) AS pct_of_sales
FROM cancellations c
JOIN (
    SELECT strftime('%Y-%m', invoice_date) AS month, SUM(revenue) AS revenue
    FROM sales GROUP BY month
) s ON s.month = strftime('%Y-%m', c.invoice_date)
GROUP BY month
ORDER BY month;
