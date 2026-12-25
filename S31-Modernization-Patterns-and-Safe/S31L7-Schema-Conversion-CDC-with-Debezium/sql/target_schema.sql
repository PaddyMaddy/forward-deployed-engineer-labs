-- The new model: real types, readable statuses, constraints the legacy table never had.
CREATE SCHEMA crm;
CREATE TABLE crm.customer (
    id              bigint PRIMARY KEY,
    name            text NOT NULL,
    status          text NOT NULL CHECK (status IN ('active', 'on_hold', 'closed')),
    credit_limit    numeric(12,2) NOT NULL CHECK (credit_limit >= 0),
    customer_since  date NOT NULL,
    source_lsn      text,                    -- where the last change came from (for audits and replays)
    synced_at       timestamptz NOT NULL DEFAULT now()
);
