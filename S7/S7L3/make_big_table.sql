-- 100,000 tickets for 5,000 customers (deterministic sample data, no randomness: everyone gets the same plans)
DROP TABLE IF EXISTS tickets_big;
CREATE TABLE tickets_big AS
SELECT g                                                         AS ticket_id,
       1 + (g * 7919) % 5000                                     AS customer_id,
       CASE WHEN g % 10 = 0 THEN 'open'
            WHEN g % 10 IN (1, 2) THEN 'in_progress'
            ELSE 'resolved' END                                   AS status,
       'P' || (1 + g % 4)                                        AS priority,
       timestamptz '2026-01-01 00:00+00' + g * interval '263 seconds' AS opened_at,
       'User' || ((g * 7919) % 5000 + 1) || '@Example.com'       AS requester_email,
       repeat('x', 80)                                           AS description
FROM generate_series(1, 100000) AS g;
ALTER TABLE tickets_big ADD PRIMARY KEY (ticket_id);
ANALYZE tickets_big;
