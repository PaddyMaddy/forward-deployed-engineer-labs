-- Target schema for the interest capability (PostgreSQL 18). Money as NUMERIC, never float.
CREATE TABLE IF NOT EXISTS account (
    acct_id       BIGINT PRIMARY KEY,
    active        CHAR(1)        NOT NULL,
    curr_bal      NUMERIC(12,2)  NOT NULL,
    credit_limit  NUMERIC(12,2)  NOT NULL,
    cyc_credit    NUMERIC(12,2)  NOT NULL,
    cyc_debit     NUMERIC(12,2)  NOT NULL,
    group_id      VARCHAR(10)    NOT NULL,
    card_num      CHAR(16)       NOT NULL
);
CREATE TABLE IF NOT EXISTS category_balance (
    acct_id  BIGINT        NOT NULL,
    type_cd  CHAR(2)       NOT NULL,
    cat_cd   SMALLINT      NOT NULL,
    bal      NUMERIC(11,2) NOT NULL,
    PRIMARY KEY (acct_id, type_cd, cat_cd)      -- the VSAM KSDS key becomes the primary key
);
CREATE TABLE IF NOT EXISTS disclosure_group (
    group_id  VARCHAR(10)  NOT NULL,
    type_cd   CHAR(2)      NOT NULL,
    cat_cd    SMALLINT     NOT NULL,
    int_rate  NUMERIC(6,2) NOT NULL,
    PRIMARY KEY (group_id, type_cd, cat_cd)
);
