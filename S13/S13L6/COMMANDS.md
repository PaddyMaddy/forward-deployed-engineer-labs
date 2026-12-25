# Migrations in Deployments, Canary, Blue-Green and Rollback: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
python -m venv .venv
pip install -r requirements.txt
```

## 2. Migrations

```bash
alembic upgrade head
alembic history
alembic current
alembic downgrade -1
alembic upgrade head
```

## 3. Releases (terminal 1: moto_server -p 5000)

```bash
$env:AWS_ENDPOINT_URL="http://127.0.0.1:5000"
python setup_lb.py --env prod
python release.py canary --env prod --bad-at 25
python release.py canary --env prod
python release.py blue-green --env prod --bad-at 100
```

## 4. Tests

```bash
pytest -q
```
