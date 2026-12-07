SELECT c.region AS region, COALESCE(SUM(p.amount_cents), 0) AS total_cents
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
LEFT JOIN payments AS p ON p.order_id = o.order_id
GROUP BY c.region
ORDER BY c.region
