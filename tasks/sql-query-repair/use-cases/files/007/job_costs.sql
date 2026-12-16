SELECT j.job_id AS job_id,
       SUM(t.amount_cents) AS tool_cost_cents,
       SUM(l.amount_cents) AS labor_cost_cents,
       SUM(t.amount_cents) + SUM(l.amount_cents) AS total_cost_cents
FROM jobs AS j
JOIN tool_purchases AS t ON t.job_id = j.job_id
JOIN labor_payments AS l ON l.job_id = j.job_id
WHERE l.status = 'paid'
GROUP BY j.job_id
ORDER BY j.job_id
