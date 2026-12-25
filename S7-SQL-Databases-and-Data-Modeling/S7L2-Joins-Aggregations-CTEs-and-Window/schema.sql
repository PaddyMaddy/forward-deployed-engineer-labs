-- PaddyMaddy service desk: a small analytics schema (PostgreSQL 18+)
DROP TABLE IF EXISTS tickets, agents, customers;

CREATE TABLE customers (
    customer_id integer PRIMARY KEY,
    name        text    NOT NULL,
    state       char(2) NOT NULL,              -- US state
    tier        text    NOT NULL CHECK (tier IN ('gold', 'silver', 'bronze'))
);

CREATE TABLE agents (
    agent_id integer PRIMARY KEY,
    name     text NOT NULL,
    team     text NOT NULL
);

CREATE TABLE tickets (
    ticket_id   integer     PRIMARY KEY,
    customer_id integer     NOT NULL REFERENCES customers,
    agent_id    integer     REFERENCES agents,              -- NULL = not assigned yet
    category    text        NOT NULL,
    priority    text        NOT NULL CHECK (priority IN ('P1', 'P2', 'P3', 'P4')),
    status      text        NOT NULL CHECK (status IN ('open', 'in_progress', 'resolved')),
    opened_at   timestamptz NOT NULL,
    resolved_at timestamptz,
    CHECK (resolved_at IS NULL OR resolved_at >= opened_at)
);
