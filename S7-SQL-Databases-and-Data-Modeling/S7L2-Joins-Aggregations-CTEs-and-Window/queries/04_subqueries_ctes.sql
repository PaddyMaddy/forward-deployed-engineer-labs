-- 4a. Subquery: customers with more tickets than the average customer who has tickets
SELECT c.name, count(*) AS tickets
FROM tickets t JOIN customers c USING (customer_id)
GROUP BY c.name
HAVING count(*) > (SELECT avg(n) FROM (SELECT count(*) AS n FROM tickets GROUP BY customer_id) per_customer)
ORDER BY tickets DESC, c.name;

-- 4b. CTEs: weekly volume and the share of P1/P2 tickets, step by step
WITH weekly AS (
    SELECT date_trunc('week', opened_at)::date AS week_start, priority
    FROM tickets
),
counted AS (
    SELECT week_start,
           count(*)                                       AS tickets,
           count(*) FILTER (WHERE priority IN ('P1', 'P2')) AS urgent
    FROM weekly
    GROUP BY week_start
)
SELECT week_start, tickets, urgent, round(100.0 * urgent / tickets) AS urgent_pct
FROM counted
ORDER BY week_start;
