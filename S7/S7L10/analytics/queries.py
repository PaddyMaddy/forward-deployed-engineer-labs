"""The KPI queries. Plain SQL (PostgreSQL), parameterized; docs/design.md names the index each one relies on."""

SLA = """CASE t.priority WHEN 'P1' THEN interval '4 hours' WHEN 'P2' THEN interval '8 hours'
                         WHEN 'P3' THEN interval '72 hours' ELSE interval '120 hours' END"""

BACKLOG = """
SELECT priority, count(*) AS open_tickets,
       round(avg(extract(epoch FROM CAST(:as_of AS timestamptz) - opened_at) / 3600)::numeric, 1) AS avg_age_hours
FROM tickets
WHERE status <> 'resolved' AND opened_at <= CAST(:as_of AS timestamptz)
GROUP BY priority
ORDER BY priority
"""

SLA_BY_TEAM = f"""
WITH scoped AS (
    SELECT coalesce(a.team, 'Unassigned') AS team,
           t.opened_at + {SLA}                                         AS due_at,
           coalesce(t.resolved_at, CAST(:as_of AS timestamptz))        AS finished_or_now
    FROM tickets t
    LEFT JOIN agents a ON a.agent_id = t.agent_id
    WHERE t.opened_at >= CAST(:as_of AS timestamptz) - make_interval(days => :days)
      AND t.opened_at <  CAST(:as_of AS timestamptz)
)
SELECT team,
       count(*)                                                       AS tickets,
       count(*) FILTER (WHERE finished_or_now > due_at)               AS breached,
       round(100.0 * count(*) FILTER (WHERE finished_or_now > due_at) / count(*), 1) AS breach_pct
FROM scoped
GROUP BY team
ORDER BY breach_pct DESC, team
"""

MTTR = """
SELECT category, count(*) AS resolved,
       round(avg(extract(epoch FROM resolved_at - opened_at) / 3600)::numeric, 1) AS mttr_hours,
       round((percentile_cont(0.9) WITHIN GROUP (ORDER BY extract(epoch FROM resolved_at - opened_at) / 3600))::numeric, 1) AS p90_hours
FROM tickets
WHERE status = 'resolved'
GROUP BY category
ORDER BY mttr_hours DESC
"""

TOP_CUSTOMERS = """
SELECT name, tickets, rank
FROM (
    SELECT c.name, count(*) AS tickets, rank() OVER (ORDER BY count(*) DESC) AS rank
    FROM tickets t JOIN customers c USING (customer_id)
    WHERE t.opened_at >= CAST(:as_of AS timestamptz) - make_interval(days => :days)
      AND t.opened_at <  CAST(:as_of AS timestamptz)
    GROUP BY c.name
) ranked
WHERE rank <= :limit
ORDER BY rank, name
"""
