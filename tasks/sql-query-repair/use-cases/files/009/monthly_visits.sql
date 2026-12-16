SELECT l.location_id AS location_id,
       l.location_name AS location_name,
       COUNT(v.visit_id) AS visit_count
FROM locations AS l
LEFT JOIN visits AS v
       ON v.location_id = l.location_id
      AND v.visit_date BETWEEN '2026-09-01' AND '2026-09-30'
GROUP BY l.location_id, l.location_name
ORDER BY l.location_id
