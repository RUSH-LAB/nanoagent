SELECT delivery_id AS delivery_id,
       CASE
           WHEN ROUND((julianday(delivered_at) - julianday(picked_up_at)) * 24 * 60) <= 15 THEN 299
           WHEN ROUND((julianday(delivered_at) - julianday(picked_up_at)) * 24 * 60) <= 30 THEN 499
           ELSE 699
       END AS delivery_fee_cents
FROM deliveries
WHERE status = 'completed'
ORDER BY delivery_id
