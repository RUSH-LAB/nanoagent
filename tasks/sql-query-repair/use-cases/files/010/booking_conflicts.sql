SELECT a.room_id AS room_id,
       a.booking_id AS booking_id_1,
       b.booking_id AS booking_id_2
FROM bookings AS a
JOIN bookings AS b
  ON b.room_id = a.room_id
 AND b.booking_id <> a.booking_id
WHERE a.starts_at <= b.ends_at
  AND b.starts_at <= a.ends_at
  AND a.status <> 'cancelled'
  AND b.status <> 'cancelled'
ORDER BY a.room_id, a.booking_id, b.booking_id
