-- Normalized service-desk schema (3NF), PostgreSQL 18+
DROP TABLE IF EXISTS ticket_tags, tags, tickets, contacts, support_contracts, customers CASCADE;

CREATE TABLE customers (
    customer_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name        text    NOT NULL UNIQUE,
    state       char(2) NOT NULL,              -- US state
    tier        text    NOT NULL CHECK (tier IN ('gold', 'silver', 'bronze'))
);

CREATE TABLE contacts (
    contact_id  integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id integer NOT NULL REFERENCES customers ON DELETE CASCADE,
    name        text    NOT NULL,
    email       text    NOT NULL
);
-- one contact per email, whatever the case (Dana@ and dana@ are the same person)
CREATE UNIQUE INDEX contacts_email_lower_uq ON contacts (lower(email));
-- PostgreSQL does not index foreign keys by itself: add one for joins and ON DELETE CASCADE
CREATE INDEX contacts_customer_idx ON contacts (customer_id);

CREATE TABLE tickets (
    ticket_id    integer      PRIMARY KEY,
    contact_id   integer      NOT NULL REFERENCES contacts,
    opened_on    date         NOT NULL,
    priority     text         NOT NULL CHECK (priority IN ('P1', 'P2', 'P3', 'P4')),
    hours_logged numeric(6,2) NOT NULL DEFAULT 0 CHECK (hours_logged >= 0)
);
CREATE INDEX tickets_contact_idx ON tickets (contact_id);

CREATE TABLE tags (
    tag_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name   text NOT NULL UNIQUE
);

CREATE TABLE ticket_tags (                      -- many-to-many: a ticket has many tags, a tag many tickets
    ticket_id integer NOT NULL REFERENCES tickets ON DELETE CASCADE,
    tag_id    integer NOT NULL REFERENCES tags,
    PRIMARY KEY (ticket_id, tag_id)
);
CREATE INDEX ticket_tags_tag_idx ON ticket_tags (tag_id);

CREATE TABLE support_contracts (                -- prepaid support hours per customer
    customer_id integer PRIMARY KEY REFERENCES customers,
    hours_left  numeric(6,2) NOT NULL CHECK (hours_left >= 0)
);
