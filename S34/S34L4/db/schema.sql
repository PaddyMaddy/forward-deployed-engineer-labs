-- ClaimPilot operational database (DA-02). Target: PostgreSQL 18 (Azure Database for PostgreSQL flexible server).
-- Written in portable SQL so the same file also loads into SQLite for tests (tools/check_lld.py).
-- Status values MUST match ClaimStatus in api/claimpilot-openapi.yaml and the state diagram in lld/ClaimPilot_LLD.md.

CREATE TABLE claims (
    id                  TEXT PRIMARY KEY,                       -- uuid
    channel             TEXT NOT NULL CHECK (channel IN ('email', 'mailroom_scan', 'portal')),
    source_reference    TEXT NOT NULL,                          -- email Message-ID or upload id
    idempotency_key     TEXT NOT NULL UNIQUE,
    received_at         TIMESTAMP NOT NULL,
    policy_no           TEXT,
    member_id           TEXT,
    claimed_amount      NUMERIC(12, 2) CHECK (claimed_amount IS NULL OR claimed_amount >= 0),
    currency            TEXT NOT NULL DEFAULT 'USD' CHECK (currency = 'USD'),
    status              TEXT NOT NULL CHECK (status IN ('received', 'extracting', 'needs_review', 'validated',
                                                        'registering', 'registered', 'deficient', 'rejected', 'failed')),
    coreclaims_claim_no TEXT UNIQUE,
    version             INTEGER NOT NULL DEFAULT 1,             -- ETag for If-Match
    created_at          TIMESTAMP NOT NULL,
    updated_at          TIMESTAMP NOT NULL
);
CREATE INDEX ix_claims_status_received ON claims (status, received_at);
CREATE INDEX ix_claims_policy ON claims (policy_no);

CREATE TABLE claim_documents (
    id          TEXT PRIMARY KEY,
    claim_id    TEXT NOT NULL REFERENCES claims (id),
    doc_type    TEXT NOT NULL CHECK (doc_type IN ('claim_form', 'itemized_bill', 'discharge_summary', 'pharmacy_bill',
                                                  'lab_report', 'medical_records', 'assignment_of_benefits', 'other')),
    blob_uri    TEXT NOT NULL,
    pages       INTEGER NOT NULL CHECK (pages > 0),
    sha256      TEXT NOT NULL,
    received_at TIMESTAMP NOT NULL,
    UNIQUE (claim_id, sha256)                                   -- the same file twice in one claim is stored once
);

CREATE TABLE extracted_fields (
    id             TEXT PRIMARY KEY,
    claim_id       TEXT NOT NULL REFERENCES claims (id),
    field_name     TEXT NOT NULL,
    value          TEXT,
    confidence     REAL NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    critical       INTEGER NOT NULL CHECK (critical IN (0, 1)),
    document_id    TEXT REFERENCES claim_documents (id),
    page           INTEGER CHECK (page IS NULL OR page > 0),
    model_id       TEXT NOT NULL,
    prompt_version TEXT NOT NULL,
    extracted_at   TIMESTAMP NOT NULL,
    UNIQUE (claim_id, field_name)
);

CREATE TABLE validations (
    id            TEXT PRIMARY KEY,
    claim_id      TEXT NOT NULL REFERENCES claims (id),
    rule_id       TEXT NOT NULL,
    result        TEXT NOT NULL CHECK (result IN ('pass', 'fail', 'warn')),
    message       TEXT,
    rules_version TEXT NOT NULL,
    checked_at    TIMESTAMP NOT NULL
);

CREATE TABLE review_tasks (
    id          TEXT PRIMARY KEY,
    claim_id    TEXT NOT NULL REFERENCES claims (id),
    reason      TEXT NOT NULL CHECK (reason IN ('low_confidence', 'rule_failed', 'schema_failed', 'duplicate_suspected', 'amount_threshold')),
    status      TEXT NOT NULL CHECK (status IN ('open', 'in_progress', 'done', 'canceled')),
    assigned_to TEXT,
    decision    TEXT CHECK (decision IS NULL OR decision IN ('approve', 'correct', 'query', 'reject')),
    decided_at  TIMESTAMP,
    created_at  TIMESTAMP NOT NULL
);
CREATE INDEX ix_review_open ON review_tasks (status, created_at);

-- Append-only: in PostgreSQL the application role gets INSERT and SELECT only (REVOKE UPDATE, DELETE).
CREATE TABLE audit_events (
    id        INTEGER PRIMARY KEY,                              -- PostgreSQL: BIGINT GENERATED ALWAYS AS IDENTITY
    claim_id  TEXT REFERENCES claims (id),
    actor     TEXT NOT NULL,                                    -- user principal name or service name
    action    TEXT NOT NULL,
    detail    TEXT NOT NULL,                                    -- JSON (PostgreSQL: JSONB)
    at        TIMESTAMP NOT NULL
);
CREATE INDEX ix_audit_claim ON audit_events (claim_id, at);
