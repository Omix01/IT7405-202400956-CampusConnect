// Task 2 CRUD demonstration on the real application collection events_participant.
// Safe to run repeatedly: every temporary document uses student IDs 2024990xx and is removed at the end.
const appDb = db.getSiblingDB("campus_events");
const people = appDb.events_participant;
const now = new Date();

print("=== Database ===");
print("Database name: " + appDb.getName());
print("Collections: " + appDb.getCollectionNames().sort().join(", "));

print("\n=== CREATE: insertOne ===");
const one = people.insertOne({
  full_name: "Demo Insert",
  student_id: "202499001",
  email: "demo.insert@students.example",
  programme: "BSc Web Development",
  created_at: now
});
printjson({ acknowledged: one.acknowledged, insertedId: one.insertedId });

print("\n=== READ: equality match with field selection/projection ===");
printjson(people.findOne(
  { student_id: "202499001" },
  { _id: 0, full_name: 1, student_id: 1, programme: 1 }
));

print("\n=== UPDATE: updateOne (single document) ===");
const u1 = people.updateOne(
  { student_id: "202499001" },
  { $set: { programme: "BSc Web Development (updated)" } }
);
printjson({ matchedCount: u1.matchedCount, modifiedCount: u1.modifiedCount });

print("\n=== CREATE: insertMany (multiple documents) ===");
const many = people.insertMany([
  { full_name: "Demo Two", student_id: "202499002", email: "demo.two@students.example", programme: "Demo Programme", created_at: now },
  { full_name: "Demo Three", student_id: "202499003", email: "demo.three@students.example", programme: "Demo Programme", created_at: now }
]);
printjson({ acknowledged: many.acknowledged, insertedCount: Object.keys(many.insertedIds).length, insertedIds: many.insertedIds });

print("\n=== UPDATE: updateMany (multiple documents) ===");
const uMany = people.updateMany(
  { student_id: { $in: ["202499002", "202499003"] } },
  { $set: { programme: "Updated Demo Programme" } }
);
printjson({ matchedCount: uMany.matchedCount, modifiedCount: uMany.modifiedCount });

print("\n=== REPLACE: replaceOne (whole document except _id) ===");
const r1 = people.replaceOne(
  { student_id: "202499002" },
  {
    full_name: "Mona Saleh",
    student_id: "202499002",
    email: "mona.saleh@students.example",
    programme: "BSc Information Systems",
    created_at: now
  }
);
printjson({ matchedCount: r1.matchedCount, modifiedCount: r1.modifiedCount });
printjson(people.findOne({ student_id: "202499002" }, { _id: 0 }));

print("\n=== DELETE: deleteOne ===");
const d1 = people.deleteOne({ student_id: "202499001" });
printjson({ acknowledged: d1.acknowledged, deletedCount: d1.deletedCount });

print("\n=== DELETE: deleteMany ===");
const dMany = people.deleteMany({ student_id: { $in: ["202499002", "202499003"] } });
printjson({ acknowledged: dMany.acknowledged, deletedCount: dMany.deletedCount });

print("\n=== Cleanup check ===");
print("Remaining temporary demo documents: " + people.countDocuments({ student_id: /^202499/ }));
