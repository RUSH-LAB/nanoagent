SELECT c.region AS region, COUNT(*) AS overdue_orders
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id AND o.due_date < '2026-10-01'
GROUP BY c.region ORDER BY c.region
