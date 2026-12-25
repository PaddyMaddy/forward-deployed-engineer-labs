# Changes to these exercise files

- `slow_queries.sql, COMMANDS.md`: `run Q3 (date_trunc('day', opened_at) = timestamptz '2026-06-15 00:00+00') in whatever time zone the server uses` is now `run SET timezone = 'UTC'; first`. Date_trunc uses the session time zone; outside UTC (checked in India, +05:30) the original query matches 0 rows while the rewritten range matches 328, so the two are not equivalent.
