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
mongosh "mongodb://127.0.0.1:27017/servicedesk", then the statements one at a time
docker exec -it redis redis-cli
pytest -q
```
