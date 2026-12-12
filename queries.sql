SELECT t.tour_name, c.country_name, h.city, h.hotel_name,
       t.start_date, t.duration_days, t.price_per_person, t.seats_total
FROM tours AS t
JOIN hotels AS h ON h.hotel_id = t.hotel_id
JOIN countries AS c ON c.country_id = h.country_id
ORDER BY t.start_date;

SELECT b.booking_id, cl.full_name, t.tour_name, b.people_count,
       b.booking_status,
       COALESCE(SUM(CASE WHEN p.payment_status = 'успішна'
                         THEN p.amount ELSE 0 END), 0) AS paid_amount
FROM bookings AS b
JOIN clients AS cl ON cl.client_id = b.client_id
JOIN tours AS t ON t.tour_id = b.tour_id
LEFT JOIN payments AS p ON p.booking_id = b.booking_id
GROUP BY b.booking_id, cl.full_name, t.tour_name,
         b.people_count, b.booking_status
ORDER BY b.booking_id;

PRAGMA table_info('bookings');
PRAGMA foreign_key_list('bookings');
PRAGMA foreign_key_check;
