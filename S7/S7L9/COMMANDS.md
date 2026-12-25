# MongoDB Documents and Redis Caching: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Real servers (optional)

```bash
docker run -d --name mongo -p 27017:27017 mongo:9.0
docker run -d --name redis -p 6379:6379 redis:8
export MONGO_URL=mongodb://localhost:27017
export REDIS_URL=redis://localhost:6379/0
```

## 2. Run

```bash
python demo.py
mongosh "mongodb://localhost:27017/servicedesk" --file mongosh_session.js
docker exec -it redis redis-cli
pytest -q
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `docker run -d --name mongo -p 27017:27017 mongo:9.0 (and redis -p 6379:6379)`: `docker run -d --name mongo -p 127.0.0.1:27017:27017 mongo:9.0 (and redis -p 127.0.0.1:6379:6379)`.
- Instead of `export MONGO_URL=mongodb://localhost:27017 / REDIS_URL=redis://localhost:6379/0`: use 127.0.0.1 in both URLs. On Windows, localhost tries IPv6 first and adds about 2 seconds to the first call.
- Instead of `mongosh "mongodb://localhost:27017/servicedesk" --file mongosh_session.js`: mongosh "mongodb://127.0.0.1:27017/servicedesk", then the statements one at a time. --file does not print each result; the video runs them line by line.
