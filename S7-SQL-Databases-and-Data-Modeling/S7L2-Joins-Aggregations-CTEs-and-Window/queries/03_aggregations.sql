-- 3. Aggregations: volume and mean time to resolve (hours) per category; only categories with 3+ tickets
SELECT category,
       count(*)                                         AS tickets,
       count(*) FILTER (WHERE status = 'resolved')      AS resolved,
       round(avg(extract(epoch FROM resolved_at - opened_at) / 3600)::numeric, 1) AS avg_hours_to_resolve
FROM tickets
GROUP BY category
HAVING count(*) >= 3
ORDER BY tickets DESC, category;
