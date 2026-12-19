# MongoDB shell scripts

Run these inside the `campus_events` database after `python manage.py seed_demo`:

```bash
mongosh "mongodb://127.0.0.1:27017/campus_events" database/mongo_shell_crud.js
mongosh "mongodb://127.0.0.1:27017/campus_events" database/mongo_shell_explain.js
```

- **`mongo_shell_crud.js`** creates, reads, updates (one and many), replaces and deletes demo participant documents in `events_participant` and cleans up after itself, so the seeded application data is unchanged.
- **`mongo_shell_explain.js`** lists the indexes and runs the two application queries with `.explain("executionStats")`, printing the winning plan, index use and documents examined.
- **`mongo_shell_indexes.js`** idempotently runs `createIndex` for the two compound application indexes and re-runs `explain("executionStats")` on the catalogue query to show index use.

If your MongoDB container is named `campus-mongo`, run inside it with:

```bash
docker exec -i campus-mongo mongosh "mongodb://127.0.0.1:27017/campus_events" --quiet < database/mongo_shell_explain.js
```
