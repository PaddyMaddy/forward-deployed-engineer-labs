-- Sample customers and contracts for the two-session experiments. Load it after schema_mysql.sql.
INSERT INTO customers (customer_id, name, state, tier) VALUES
    (1, 'Acme Retail (sample)', 'CO', 'gold'),
    (2, 'Lone Star Foods (sample)', 'TX', 'gold'),
    (3, 'Great Lakes Parts (sample)', 'IL', 'silver');
INSERT INTO support_contracts (customer_id, hours_left) VALUES (1, 10.00), (2, 10.00), (3, 10.00);
