# Changes to these exercise files

- `COMMANDS.md`: `redis-cli -u redis://localhost:6379/0` is now `docker exec -it redis redis-cli`. Redis-cli is not available natively on Windows.
- `COMMANDS.md`: `docker run -d --name mongo -p 27017:27017 mongo:9.0 (and redis -p 6379:6379)` is now `docker run -d --name mongo -p 127.0.0.1:27017:27017 mongo:9.0 (and redis -p 127.0.0.1:6379:6379)`.
- `COMMANDS.md`: `export MONGO_URL=mongodb://localhost:27017 / REDIS_URL=redis://localhost:6379/0` is now `use 127.0.0.1 in both URLs`. On Windows, localhost tries IPv6 first and adds about 2 seconds to the first call.
- `COMMANDS.md`: `mongosh "mongodb://localhost:27017/servicedesk" --file mongosh_session.js` is now `mongosh "mongodb://127.0.0.1:27017/servicedesk", then the statements one at a time`. --file does not print each result; the video runs them line by line.
