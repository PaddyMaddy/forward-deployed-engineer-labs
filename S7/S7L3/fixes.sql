-- F1: composite index in the order of the query: equality columns first, then the sort column
CREATE INDEX tickets_big_customer_status_opened ON tickets_big (customer_id, status, opened_at DESC);

-- F2: expression index that matches lower(requester_email)
CREATE INDEX tickets_big_lower_email ON tickets_big (lower(requester_email));

-- F3: plain index on opened_at; Q3 is rewritten as a range so the index can be used (see Q3_FIXED)
CREATE INDEX tickets_big_opened ON tickets_big (opened_at);
ANALYZE tickets_big;
