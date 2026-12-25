-- CRM system of record (PostgreSQL)
CREATE SCHEMA IF NOT EXISTS crm;
DROP TABLE IF EXISTS crm.accounts;
CREATE TABLE crm.accounts (account_id text PRIMARY KEY, name text NOT NULL, state char(2) NOT NULL, zip char(5) NOT NULL,
                           email text, credit_limit numeric(12,2), status text NOT NULL);
INSERT INTO crm.accounts VALUES
    ('A-1001', 'Acme Retail (sample)', 'CO', '80202', 'ap@example.com', 12500.0, 'active'),
    ('A-1002', 'José Ramírez (sample)', 'TX', '73301', 'jose.ramirez@example.com', 1250.5, 'active'),
    ('A-1003', 'Zoë Hart Design (sample)', 'IL', '60601', 'info@example.com', 5000.0, 'active'),
    ('A-1004', 'Kite Logistics (sample)', 'WA', '98101', 'ops@example.com', 0.0, 'closed'),
    ('A-1005', 'Blue Harbor Bank (sample)', 'MA', '02108', NULL, 50000.0, 'active'),
    ('A-1006', 'Lone Star Foods (sample)', 'TX', '75201', 'finance@example.com', 3000.0, 'active'),
    ('A-1008', 'Great Lakes Parts (sample)', 'IL', '60601', 'billing@example.com', 2000.0, 'active');
