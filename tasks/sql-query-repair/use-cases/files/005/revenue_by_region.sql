SELECT c.region AS region, SUM(p.amount_cents) AS total_cents
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.customer_id
JOIN payments AS p ON p.order_id IN (SELECT order_id FROM orders WHERE customer_id = c.customer_id)
GROUP BY c.region
ORDER BY c.region
