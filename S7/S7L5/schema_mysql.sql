-- The same schema for MySQL 9.7 LTS / 8.4 LTS (InnoDB). Differences from PostgreSQL are marked.
DROP TABLE IF EXISTS ticket_tags, tags, tickets, contacts, support_contracts, customers;

CREATE TABLE customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,                     -- MySQL: AUTO_INCREMENT, not IDENTITY
    name        VARCHAR(200) NOT NULL UNIQUE,                       -- MySQL: TEXT cannot be UNIQUE without a prefix
    state       CHAR(2)      NOT NULL,
    tier        ENUM('gold', 'silver', 'bronze') NOT NULL           -- or a CHECK (enforced since 8.0.16)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci;

CREATE TABLE contacts (
    contact_id  INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT          NOT NULL,
    name        VARCHAR(200) NOT NULL,
    email       VARCHAR(254) NOT NULL,
    UNIQUE KEY contacts_email_uq (email),                           -- the _ai_ci collation already ignores case
    CONSTRAINT contacts_customer_fk FOREIGN KEY (customer_id)      -- InnoDB indexes foreign keys by itself
        REFERENCES customers (customer_id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4;

CREATE TABLE tickets (
    ticket_id    INT PRIMARY KEY,
    contact_id   INT          NOT NULL,
    opened_on    DATE         NOT NULL,
    priority     CHAR(2)      NOT NULL CHECK (priority IN ('P1', 'P2', 'P3', 'P4')),
    hours_logged DECIMAL(6,2) NOT NULL DEFAULT 0 CHECK (hours_logged >= 0),
    CONSTRAINT tickets_contact_fk FOREIGN KEY (contact_id) REFERENCES contacts (contact_id)
) ENGINE = InnoDB;

CREATE TABLE tags (
    tag_id INT AUTO_INCREMENT PRIMARY KEY,
    name   VARCHAR(100) NOT NULL UNIQUE
) ENGINE = InnoDB;

CREATE TABLE ticket_tags (
    ticket_id INT NOT NULL,
    tag_id    INT NOT NULL,
    PRIMARY KEY (ticket_id, tag_id),
    CONSTRAINT tt_ticket_fk FOREIGN KEY (ticket_id) REFERENCES tickets (ticket_id) ON DELETE CASCADE,
    CONSTRAINT tt_tag_fk FOREIGN KEY (tag_id) REFERENCES tags (tag_id)
) ENGINE = InnoDB;

CREATE TABLE support_contracts (
    customer_id INT PRIMARY KEY,
    hours_left  DECIMAL(6,2) NOT NULL CHECK (hours_left >= 0),
    CONSTRAINT sc_customer_fk FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
) ENGINE = InnoDB;
