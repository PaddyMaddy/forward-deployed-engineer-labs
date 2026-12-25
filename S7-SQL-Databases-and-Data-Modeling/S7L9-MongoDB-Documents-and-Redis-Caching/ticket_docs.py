"""Tickets as MongoDB documents: one document per ticket with its comments and tags embedded.

Embed what is read together and bounded (comments of one ticket, tags); reference what is shared and large
(the customer, by id). Every query below is backed by an index created in ensure_indexes().
"""
from __future__ import annotations

from datetime import UTC, datetime

from pymongo import ASCENDING, DESCENDING

TICKETS = [
    {"_id": "INC0010001", "customer_id": 1, "priority": "P2", "status": "open", "tags": ["payroll", "export"],
     "opened_at": datetime(2026, 11, 26, 7, 5, tzinfo=UTC), "comments": [{"by": "Paddy", "text": "Export job log attached."}]},
    {"_id": "INC0010002", "customer_id": 3, "priority": "P2", "status": "open", "tags": ["vpn", "network"],
     "opened_at": datetime(2026, 11, 27, 9, 0, tzinfo=UTC), "comments": []},
    {"_id": "INC0010003", "customer_id": 1, "priority": "P4", "status": "resolved", "tags": ["email"],
     "opened_at": datetime(2026, 11, 20, 12, 0, tzinfo=UTC), "comments": [{"by": "Maddy", "text": "Mailbox rule fixed."}]},
    {"_id": "INC0010004", "customer_id": 5, "priority": "P1", "status": "open", "tags": ["hardware", "safety"],
     "opened_at": datetime(2026, 11, 27, 10, 30, tzinfo=UTC), "comments": []},
    {"_id": "INC0010005", "customer_id": 3, "priority": "P3", "status": "open", "tags": ["vpn"],
     "opened_at": datetime(2026, 11, 28, 15, 10, tzinfo=UTC), "comments": []},
]


def ensure_indexes(col) -> list[str]:
    col.create_index([("customer_id", ASCENDING), ("opened_at", DESCENDING)], name="customer_recent")
    col.create_index([("tags", ASCENDING)], name="tags")                       # multikey index on an array
    col.create_index([("status", ASCENDING), ("priority", ASCENDING)], name="status_priority")
    return sorted(col.index_information())


def load(col) -> int:
    col.delete_many({})
    return len(col.insert_many(TICKETS).inserted_ids)


def open_for_customer(col, customer_id: int) -> list[str]:
    cur = col.find({"customer_id": customer_id, "status": "open"}, {"_id": 1}).sort("opened_at", DESCENDING)
    return [d["_id"] for d in cur]


def add_comment(col, ticket: str, by: str, text: str) -> int:
    col.update_one({"_id": ticket}, {"$push": {"comments": {"by": by, "text": text}}, "$set": {"status": "in_progress"}})
    return len(col.find_one({"_id": ticket})["comments"])


def open_by_tag(col) -> list[tuple[str, int]]:
    pipeline = [
        {"$match": {"status": {"$ne": "resolved"}}},
        {"$unwind": "$tags"},
        {"$group": {"_id": "$tags", "open": {"$sum": 1}}},
        {"$sort": {"open": -1, "_id": 1}},
    ]
    return [(d["_id"], d["open"]) for d in col.aggregate(pipeline)]
