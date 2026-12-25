-- 1. Filter and sort: the open queue, most urgent first, oldest first within a priority
SELECT ticket_id, priority, status, category, opened_at
FROM tickets
WHERE status <> 'resolved'
  AND priority IN ('P1', 'P2')
ORDER BY priority, opened_at;
