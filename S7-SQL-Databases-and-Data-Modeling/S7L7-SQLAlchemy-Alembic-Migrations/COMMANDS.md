# SQLAlchemy, Alembic Migrations and Fixing N+1 Queries: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Migrations

```bash
alembic history
alembic upgrade head
alembic current
alembic check
DATABASE_URL=postgresql://localhost/servicedesk alembic upgrade 0001:0002 --sql
alembic downgrade base
```

## 2. Demo and tests

```bash
python demo_n_plus_one.py
pytest -q
```

## 3. New migration after changing a model

```bash
alembic revision --autogenerate -m "add tickets.channel"
alembic upgrade head
```
