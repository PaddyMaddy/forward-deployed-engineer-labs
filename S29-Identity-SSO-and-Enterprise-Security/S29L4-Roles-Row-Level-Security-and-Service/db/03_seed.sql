-- 03_seed.sql: sample rows for two tenants (run as the owner; FORCE RLS needs the owner to bypass for seeding,
-- so this script uses a superuser session).
INSERT INTO helpdesk.tickets (tenant_id, title, owner, sensitivity) VALUES
 ('paddymaddy',   'VPN drops every 10 minutes',              'paddy', 'internal'),
 ('paddymaddy',   'Payroll export job failed overnight',     'maddy', 'confidential'),
 ('paddymaddy',   'Invoice approval email not received',     'maddy', 'internal'),
 ('acme-sample',  'Acme (sample): printer offline on floor 3', 'acme.user', 'internal'),
 ('acme-sample',  'Acme (sample): salary file access request', 'acme.user', 'confidential');
