# The same tickets in Amazon DynamoDB: design from the access patterns

DynamoDB has no joins and no ad-hoc queries: you list the questions first, then choose keys so each question is one
`Query` on a partition key (PK), optionally narrowed by the sort key (SK). Several entity types share one table.

| Access pattern | Key condition | Index |
|---|---|---|
| A ticket with its comments | PK = `TICKET#INC0010002` | table |
| A customer's tickets, newest first | PK = `CUST#3`, SK begins_with `TICKET#`, ScanIndexForward = false | table |
| Open tickets by priority | GSI1PK = `STATUS#open`, GSI1SK begins_with `P1#` | GSI1 |

| PK | SK | Other attributes |
|---|---|---|
| `CUST#3` | `PROFILE` | name = Lone Star Foods (sample), tier = gold |
| `CUST#3` | `TICKET#2026-11-27T09:00Z#INC0010002` | priority = P2, status = open, GSI1PK = STATUS#open, GSI1SK = P2#2026-11-27T09:00Z |
| `TICKET#INC0010002` | `META` | customer_id = 3, tags = [vpn, network] |
| `TICKET#INC0010002` | `COMMENT#2026-11-27T10:15Z` | by = Maddy, text = Asked for VPN client logs. |

Things that differ from MongoDB and SQL:
- Capacity is per partition: spread writes across many PK values (no "all open tickets under one PK").
- Items are limited to 400 KB: comments live as their own items, not one growing array.
- Strongly consistent reads exist on the table, not on global secondary indexes (those are eventually consistent).
- Changing an access pattern later can mean a new GSI or a data migration: design keys with the team first.
