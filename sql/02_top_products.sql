-- Q2: Which products bring in the most money?
-- Postage, manual adjustments and bank charges are not products, so they are excluded.
SELECT
    stock_code,
    description,
    ROUND(SUM(revenue), 2) AS revenue,
    SUM(quantity)          AS units_sold
FROM sales
WHERE description NOT LIKE '%POSTAGE%'
  AND description NOT LIKE '%Manual%'
  AND description NOT LIKE '%BANK CHARGES%'
  AND description NOT LIKE '%Adjust bad debt%'
GROUP BY stock_code
ORDER BY revenue DESC
LIMIT 10;
