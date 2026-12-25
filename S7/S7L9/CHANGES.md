# Changes to these exercise files

- `COMMANDS.md`: `mongosh "mongodb://localhost:27017/servicedesk" --file mongosh_session.js` is now `mongosh "mongodb://127.0.0.1:27017/servicedesk", then the statements one at a time`. --file does not print each result; the video runs them line by line.
- `COMMANDS.md`: `redis-cli -u redis://localhost:6379/0` is now `docker exec -it redis redis-cli`. Redis-cli is not available natively on Windows.
- Sample email addresses of the team are replaced with example addresses.
