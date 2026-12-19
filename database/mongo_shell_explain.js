// Task 2: indexes and two representative application queries with explain("executionStats").
// Run after seed_demo. Read-only: does not change any data.
const appDb = db.getSiblingDB("campus_events");
const events = appDb.events_event;
const registrations = appDb.events_registration;

print("=== Collections ===");
print(appDb.getCollectionNames().sort().join(", "));

print("\n=== Indexes on events_event ===");
printjson(events.getIndexes().map(i => ({ name: i.name, key: i.key, unique: !!i.unique })));
print("\n=== Indexes on events_registration ===");
printjson(registrations.getIndexes().map(i => ({ name: i.name, key: i.key, unique: !!i.unique })));

print("\n=== QUERY 1: public catalogue filter (category + status + start date, sorted) ===");
const filter1 = {
  status: "published",
  category: "Technology",
  starts_at: { $gte: ISODate("2026-12-19T00:00:00Z") }
};
const projection1 = { _id: 0, title: 1, starts_at: 1, capacity: 1, venue: 1, club_id: 1 };
print("Query filter: " + EJSON.stringify(filter1));
print("Projection: " + EJSON.stringify(projection1));
print("Sort: { starts_at: 1 }");
const cursor1 = events.find(filter1, projection1).sort({ starts_at: 1 });
print("Documents returned:");
printjson(cursor1.toArray());
const e1 = events.find(filter1, projection1).sort({ starts_at: 1 }).explain("executionStats");
print("winningPlan:");
printjson(e1.queryPlanner.winningPlan);
print("executionStats:");
printjson({
  nReturned: e1.executionStats.nReturned,
  totalKeysExamined: e1.executionStats.totalKeysExamined,
  totalDocsExamined: e1.executionStats.totalDocsExamined,
  executionTimeMillis: e1.executionStats.executionTimeMillis,
  indexUsed: (e1.queryPlanner.winningPlan.inputStage || {}).indexName || (e1.queryPlanner.winningPlan.inputStage && e1.queryPlanner.winningPlan.inputStage.inputStage || {}).indexName || null
});

print("\n=== QUERY 2: confirmed attendee list for one event, sorted by registration time ===");
const targetEvent = events.findOne({ title: "Robotics Bootcamp: Build Your First Line Follower" }, { _id: 1, title: 1, capacity: 1 });
print("Event selected: " + EJSON.stringify(targetEvent));
const filter2 = { event_id: targetEvent._id, status: "confirmed" };
const projection2 = { _id: 0, participant_id: 1, reference: 1, status: 1, registered_at: 1 };
print("Query filter: " + EJSON.stringify(filter2));
print("Projection: " + EJSON.stringify(projection2));
print("Sort: { registered_at: 1 }");
const cursor2 = registrations.find(filter2, projection2).sort({ registered_at: 1 });
print("Documents returned:");
printjson(cursor2.toArray());
const e2 = registrations.find(filter2, projection2).sort({ registered_at: 1 }).explain("executionStats");
print("winningPlan:");
printjson(e2.queryPlanner.winningPlan);
print("executionStats:");
printjson({
  nReturned: e2.executionStats.nReturned,
  totalKeysExamined: e2.executionStats.totalKeysExamined,
  totalDocsExamined: e2.executionStats.totalDocsExamined,
  executionTimeMillis: e2.executionStats.executionTimeMillis,
  indexUsed: (e2.queryPlanner.winningPlan.inputStage || {}).indexName || (e2.queryPlanner.winningPlan.inputStage && e2.queryPlanner.winningPlan.inputStage.inputStage || {}).indexName || null
});
