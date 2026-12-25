# Analytics API: design notes

## Data model (3NF, PostgreSQL)
```mermaid
erDiagram
    customers ||--o{ tickets : raises
    agents    |o--o{ tickets : works_on
    customers { int customer_id PK
                text name
                char state
                text tier }
    agents    { int agent_id PK
                text name
                text team }
    tickets   { int ticket_id PK
                int customer_id FK
                int agent_id FK "NULL = unassigned"
                text category
                text priority "P1..P4"
                text status "open, in_progress, resolved"
                timestamptz opened_at
                timestamptz resolved_at }
```

## Endpoints, the SQL behind them and the index each one uses
| Endpoint | SQL technique | Index |
|---|---|---|
| `GET /kpis/backlog` | GROUP BY + avg age | `tickets_status_priority_idx` |
| `GET /kpis/sla?days=30` | CTE + FILTER aggregate, SLA per priority | `tickets_opened_at_idx` |
| `GET /kpis/mttr` | avg + percentile_cont(0.9) | (small table: sequential scan is fine) |
| `GET /customers/top?days=30&limit=5` | window function rank() | `tickets_opened_at_idx`, `tickets_customer_idx` |

## Choices
- PostgreSQL, not MongoDB: the questions are joins and aggregations across customers, agents and tickets.
  MySQL 9.7 / 8.4 would also work; the SQL differs in `FILTER` (use `SUM(CASE ...)`), `make_interval` and `percentile_cont`.
- Redis cache-aside, 60 s TTL: KPIs may be a minute old; the key is the KPI name plus its parameters.
- `as_of` parameter: every KPI can be recomputed for a past moment (audits, reproducible tests).
- Read-only service: no writes, so no cache invalidation is needed; a write API would delete the `kpi:*` keys it affects.

## Open items
- `GET /kpis/mttr` has no `as_of` parameter yet.
- Check the query plans on a larger copy of the data: on this small table the planner may choose a sequential scan.
- Connect with a database role that can only read these three tables.
- Add authentication, and a limit on how often each client can call the API.
- Give the Redis server a password and a private network.
