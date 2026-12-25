-- 02_policies.sql: row-level security. Every query by pm_app sees only its tenant's rows, and confidential
-- rows only when the user's role is agent or admin. The service account reads all tenants but no confidential rows.
ALTER TABLE helpdesk.tickets ENABLE ROW LEVEL SECURITY;
ALTER TABLE helpdesk.tickets FORCE ROW LEVEL SECURITY;      -- the table owner is filtered too

-- The app sets these per transaction:  SELECT set_config('app.tenant_id', 'paddymaddy', true);
-- current_setting(..., true) returns NULL when not set, and NULL never matches: forgetting it shows no rows (fails closed).
CREATE POLICY tenant_isolation ON helpdesk.tickets FOR ALL TO pm_app
    USING (tenant_id = current_setting('app.tenant_id', true))
    WITH CHECK (tenant_id = current_setting('app.tenant_id', true));

CREATE POLICY confidential_needs_agent ON helpdesk.tickets AS RESTRICTIVE FOR SELECT TO pm_app
    USING (sensitivity <> 'confidential' OR current_setting('app.user_role', true) IN ('agent', 'admin'));

CREATE POLICY reporting_read ON helpdesk.tickets FOR SELECT TO pm_svc_reporting
    USING (sensitivity <> 'confidential');
