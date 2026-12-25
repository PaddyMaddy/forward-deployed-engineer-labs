# PostgreSQL and MySQL Schemas, Transactions and Indexes: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. PostgreSQL (starts its own database unless DATABASE_URL is set)

```bash
python normalize.py
python concurrency.py
pytest -q
```

## 2. MySQL (needs a MySQL server, e.g. docker run -d -p 3306:3306 -e MYSQL_ROOT_PASSWORD=change-me mysql:9.7)

```bash
mysql -h 127.0.0.1 -u root -p
CREATE DATABASE servicedesk; USE servicedesk;
SOURCE schema_mysql.sql;
SHOW TABLES;
SHOW INDEX FROM contacts;
SOURCE seed_mysql.sql;
```

## 3. Two MySQL sessions: the row lock

Open a second terminal with `mysql -h 127.0.0.1 -u root servicedesk`. Run the lines in this order:

```sql
-- session A
START TRANSACTION;
SELECT hours_left FROM support_contracts WHERE customer_id = 1 FOR UPDATE;
-- session B: the SELECT waits
START TRANSACTION;
SELECT hours_left FROM support_contracts WHERE customer_id = 1 FOR UPDATE;
-- session A
UPDATE support_contracts SET hours_left = 8 WHERE customer_id = 1;
COMMIT;
-- session B: now it reads 8.00
UPDATE support_contracts SET hours_left = 6 WHERE customer_id = 1;
COMMIT;
```

## 4. Two MySQL sessions: the deadlock

```sql
-- session A
START TRANSACTION;
UPDATE support_contracts SET hours_left = hours_left - 1 WHERE customer_id = 1;
-- session B
START TRANSACTION;
UPDATE support_contracts SET hours_left = hours_left - 1 WHERE customer_id = 2;
-- session A: waits for B
UPDATE support_contracts SET hours_left = hours_left + 1 WHERE customer_id = 2;
-- session B: closes the circle; one of the two sessions gets ERROR 1213
UPDATE support_contracts SET hours_left = hours_left + 1 WHERE customer_id = 1;
-- the session without the error
COMMIT;
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `mysql -h 127.0.0.1 -u root -p`: `mysql -h 127.0.0.1 -u root`.
