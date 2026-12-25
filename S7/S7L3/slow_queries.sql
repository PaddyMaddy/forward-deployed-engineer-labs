-- Q1: a customer's open tickets, newest first (the portal's home page)
SELECT ticket_id, priority, opened_at FROM tickets_big
WHERE customer_id = 4191 AND status = 'open'
ORDER BY opened_at DESC LIMIT 20;

-- Q2: look up tickets by requester email, typed in any case
SELECT ticket_id, status FROM tickets_big
WHERE lower(requester_email) = 'user4191@example.com';

-- Q3: one day of tickets (written with a function on the column)
SELECT count(*) FROM tickets_big
WHERE date_trunc('day', opened_at) = timestamptz '2026-06-15 00:00+00';
