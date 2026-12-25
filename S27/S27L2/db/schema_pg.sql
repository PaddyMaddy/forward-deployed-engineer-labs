-- PostgreSQL 19 version of the same controls (pg_cron 1.6 for the schedule).
CREATE TABLE conversations (
    id              bigserial PRIMARY KEY,
    tenant          text NOT NULL,
    user_ref        text NOT NULL,                 -- HMAC pseudonym, never the email
    created_at      timestamptz NOT NULL DEFAULT now(),
    retention_class text NOT NULL CHECK (retention_class IN ('chat', 'ticket_link')),
    tags            text[] NOT NULL DEFAULT '{}',
    question        text NOT NULL,                 -- stored only after redaction
    answer          text NOT NULL
);
CREATE INDEX ON conversations (retention_class, created_at);

CREATE TABLE audit_log (
    id        bigserial PRIMARY KEY,
    ts        timestamptz NOT NULL DEFAULT now(),
    actor     text NOT NULL,
    action    text NOT NULL,
    resource  text NOT NULL,
    details   jsonb NOT NULL,
    prev_hash text NOT NULL,
    hash      text NOT NULL
);
-- Append-only: the application role can insert and read, never change or delete
REVOKE UPDATE, DELETE, TRUNCATE ON audit_log FROM PUBLIC;
GRANT SELECT, INSERT ON audit_log TO copilot_app;
GRANT SELECT, INSERT, DELETE ON conversations TO copilot_app;

CREATE OR REPLACE PROCEDURE purge_expired() LANGUAGE sql AS $$
    DELETE FROM conversations WHERE retention_class = 'chat'        AND created_at < now() - interval '30 days'  AND NOT 'legal_hold' = ANY(tags);
    DELETE FROM conversations WHERE retention_class = 'ticket_link' AND created_at < now() - interval '365 days' AND NOT 'legal_hold' = ANY(tags);
$$;
-- Run every night at 02:15 UTC inside the database (pg_cron); the application also writes the audit entry
SELECT cron.schedule('copilot-retention', '15 2 * * *', 'CALL purge_expired()');
-- Ship audit_log copies daily to write-once storage (for example object storage with object lock) for tamper evidence
