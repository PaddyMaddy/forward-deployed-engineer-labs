-- 5a. ROW_NUMBER: the latest ticket of each customer
SELECT customer_id, ticket_id, opened_at
FROM (
    SELECT customer_id, ticket_id, opened_at,
           row_number() OVER (PARTITION BY customer_id ORDER BY opened_at DESC) AS rn
    FROM tickets
) latest
WHERE rn = 1
ORDER BY customer_id;

-- 5b. RANK: agents by resolved tickets (ties share a rank)
SELECT a.name, count(*) AS resolved,
       rank() OVER (ORDER BY count(*) DESC) AS rnk
FROM tickets t JOIN agents a USING (agent_id)
WHERE t.status = 'resolved'
GROUP BY a.name
ORDER BY rnk, a.name;

-- 5c. Running total and gap to the previous ticket of the same customer (LAG)
SELECT ticket_id, customer_id, opened_at::date AS day,
       count(*) OVER (ORDER BY opened_at)                                    AS running_total,
       opened_at - lag(opened_at) OVER (PARTITION BY customer_id ORDER BY opened_at) AS since_previous
FROM tickets
WHERE customer_id = 3
ORDER BY opened_at;
