# Changes to these exercise files

- `pgtemp.py`: `-c listen_addresses=127.0.0.1` is now `-c listen_addresses=127.0.0.1 -c timezone=UTC (corrected file in exercise_fixed)`. On a PC outside UTC the temporary PostgreSQL returns local times and one test fails.
- `COMMANDS.md`: `alembic upgrade 0001:0002 --sql   # with DATABASE_URL pointing at PostgreSQL` is now `DATABASE_URL=postgresql://localhost/servicedesk alembic upgrade 0001:0002 --sql`. Shows how to set the variable; no server is needed because the SQL is only printed.
