SELECT p.position_id AS position_id,
       p.position_name AS position_name,
       s.candidate_id AS selected_candidate_id
FROM positions AS p
LEFT JOIN ballot_selections AS s ON s.position_id = p.position_id
JOIN voters AS v ON v.voter_id = s.voter_id
WHERE v.voter_id = 1042
  AND v.registration_status = 'confirmed'
ORDER BY p.position_id
