// The same steps typed in mongosh (MongoDB Shell 2.x), connected with: mongosh "mongodb://localhost:27017/servicedesk"
db.tickets.insertOne({
  _id: "INC0010006", customer_id: 1, priority: "P3", status: "open", tags: ["email"],
  opened_at: new Date("2026-11-29T08:45:00Z"), comments: []
});
db.tickets.createIndex({ customer_id: 1, opened_at: -1 }, { name: "customer_recent" });
db.tickets.find({ customer_id: 3, status: "open" }, { _id: 1 }).sort({ opened_at: -1 });
db.tickets.updateOne({ _id: "INC0010002" }, { $push: { comments: { by: "Maddy", text: "Asked for VPN client logs." } }, $set: { status: "in_progress" } });
db.tickets.aggregate([
  { $match: { status: { $ne: "resolved" } } },
  { $unwind: "$tags" },
  { $group: { _id: "$tags", open: { $sum: 1 } } },
  { $sort: { open: -1, _id: 1 } }
]);
// Prove the query uses the index: look for IXSCAN (not COLLSCAN) in the winning plan
db.tickets.find({ customer_id: 3, status: "open" }).sort({ opened_at: -1 }).explain("queryPlanner").queryPlanner.winningPlan;
