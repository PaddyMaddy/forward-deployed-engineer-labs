-- 2a. INNER JOIN: open work with customer and agent names (unassigned tickets need a LEFT JOIN to agents)
SELECT t.ticket_id, c.name AS customer, coalesce(a.name, '(unassigned)') AS agent, t.priority
FROM tickets t
JOIN customers c ON c.customer_id = t.customer_id
LEFT JOIN agents a ON a.agent_id = t.agent_id
WHERE t.status <> 'resolved'
ORDER BY t.ticket_id;

-- 2b. Anti-join: customers that never raised a ticket
SELECT c.customer_id, c.name
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM tickets t WHERE t.customer_id = c.customer_id);
