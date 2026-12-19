// Task 2 evidence: idempotently ensure the two application indexes exist using createIndex,
// then re-run explain("executionStats") on the public catalogue query to show index use.
// Read-only for application data. Run after seed_demo:
//   docker exec -i campus-mongo mongosh --quiet "mongodb://127.0.0.1:27017/campus_events" < database/mongo_shell_indexes.js
const app = db.getSiblingDB("campus_events");
print("=== createIndex demonstration (events_event) ===");
printjson(app.events_event.createIndex(
  { status: 1, category: 1, starts_at: 1 },
  { name: "evt_status_cat_date_idx" }
));
print("=== createIndex demonstration (events_registration) ===");
printjson(app.events_registration.createIndex(
  { event_id: 1, status: 1, registered_at: 1 },
  { name: "reg_evt_status_date_idx" }
));
print("=== Explain for the indexed catalogue query uses ===");
const e = app.events_event.find(
  { status: "published", category: "Technology", starts_at: { $gte: ISODate("2026-12-19T00:00:00Z") } },
  { _id: 0, title: 1, starts_at: 1, capacity: 1, venue: 1, club_id: 1 }
).sort({ starts_at: 1 }).explain("executionStats");
const plan = e.queryPlanner.winningPlan;
const ix = plan.inputStage.inputStage;
printjson({
  indexName: ix.indexName,
  stage: ix.stage,
  parentStage: plan.inputStage.stage,
  nReturned: e.executionStats.nReturned,
  totalKeysExamined: e.executionStats.totalKeysExamined,
  totalDocsExamined: e.executionStats.totalDocsExamined
});
