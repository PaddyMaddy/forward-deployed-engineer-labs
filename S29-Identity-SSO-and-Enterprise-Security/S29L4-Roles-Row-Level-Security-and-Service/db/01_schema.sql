-- Before you run this file, replace each <choose-a-local-password> placeholder with a password you choose.
-- Use it only on your own machine and never commit it.
-- 01_schema.sql: run as a superuser or the database owner, once.
-- Three database roles: the table owner, the web app, and a reporting service account.
CREATE ROLE pm_owner NOLOGIN;
CREATE ROLE pm_app LOGIN PASSWORD '<choose-a-local-password>' NOBYPASSRLS;
CREATE ROLE pm_svc_reporting LOGIN PASSWORD '<choose-a-local-password>' NOBYPASSRLS;

CREATE SCHEMA helpdesk AUTHORIZATION pm_owner;
SET ROLE pm_owner;
CREATE TABLE helpdesk.tickets (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tenant_id   text NOT NULL,
    title       text NOT NULL,
    owner       text NOT NULL,
    sensitivity text NOT NULL DEFAULT 'internal' CHECK (sensitivity IN ('internal', 'confidential')),
    status      text NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'closed'))
);
CREATE INDEX ON helpdesk.tickets (tenant_id);
RESET ROLE;

GRANT USAGE ON SCHEMA helpdesk TO pm_app, pm_svc_reporting;
GRANT SELECT, INSERT, UPDATE ON helpdesk.tickets TO pm_app;          -- no DELETE for the app
GRANT SELECT ON helpdesk.tickets TO pm_svc_reporting;                -- read only
