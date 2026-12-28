-- Q4: Do repeat customers matter more than one-time buyers?
-- Guest orders (no customer_id) are left out because they cannot be grouped into a customer.
WITH per_customer AS (
    SELECT
        customer_id,
        COUNT(DISTINCT invoice_no) AS orders,
        SUM(revenue)               AS revenue
    FROM sales
    WHERE customer_id IS NOT NULL
    GROUP BY customer_id
),
buckets AS (
    SELECT
        CASE
            WHEN orders = 1  THEN '1 order'
            WHEN orders <= 4 THEN '2-4 orders'
            WHEN orders <= 10 THEN '5-10 orders'
            ELSE '11+ orders'
        END AS segment,
        COUNT(*)   AS customers,
        SUM(revenue) AS revenue
    FROM per_customer
    GROUP BY segment
)
SELECT
    segment,
    customers,
    ROUND(100.0 * customers / (SELECT COUNT(*) FROM per_customer), 1) AS pct_of_customers,
    ROUND(revenue, 2)                                                AS revenue,
    ROUND(100.0 * revenue / (SELECT SUM(revenue) FROM per_customer), 1) AS pct_of_revenue
FROM buckets
ORDER BY revenue DESC;
