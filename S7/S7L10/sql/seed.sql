-- Sample data (fictional PaddyMaddy customers and tickets; times are in UTC)
SET TIME ZONE 'UTC';

INSERT INTO customers VALUES
    (1, 'Acme Retail (sample)', 'CO', 'gold'),
    (2, 'Great Lakes Parts (sample)', 'IL', 'silver'),
    (3, 'Lone Star Foods (sample)', 'TX', 'gold'),
    (4, 'Blue Harbor Bank (sample)', 'MA', 'gold'),
    (5, 'Desert Sun Clinics (sample)', 'AZ', 'silver'),
    (6, 'Kite Logistics (sample)', 'WA', 'bronze');

INSERT INTO agents VALUES
    (1, 'Paddy', 'Network Operations'),
    (2, 'Maddy', 'Service Desk'),
    (3, 'Jordan Lee (sample)', 'Identity and Access'),
    (4, 'Alex Rivera (sample)', 'End-User Computing');

INSERT INTO tickets VALUES
    (1001, 1, 1, 'network', 'P2', 'resolved', '2026-11-02 09:15+00', '2026-11-02 14:40+00'),
    (1002, 1, 2, 'access', 'P3', 'resolved', '2026-11-02 11:05+00', '2026-11-03 10:00+00'),
    (1003, 3, 1, 'network', 'P1', 'resolved', '2026-11-03 07:50+00', '2026-11-03 10:20+00'),
    (1004, 4, 3, 'access', 'P2', 'resolved', '2026-11-03 13:30+00', '2026-11-03 18:10+00'),
    (1005, 2, 4, 'hardware', 'P4', 'resolved', '2026-11-04 08:00+00', '2026-11-07 16:00+00'),
    (1006, 3, 2, 'payroll', 'P3', 'resolved', '2026-11-05 10:45+00', '2026-11-06 12:15+00'),
    (1007, 5, 4, 'hardware', 'P3', 'resolved', '2026-11-06 09:30+00', '2026-11-09 11:00+00'),
    (1008, 4, 1, 'network', 'P1', 'resolved', '2026-11-09 06:40+00', '2026-11-09 09:05+00'),
    (1009, 1, 3, 'access', 'P4', 'resolved', '2026-11-10 14:00+00', '2026-11-12 09:30+00'),
    (1010, 3, 3, 'access', 'P2', 'resolved', '2026-11-11 08:20+00', '2026-11-11 15:45+00'),
    (1011, 2, 2, 'general', 'P4', 'resolved', '2026-11-12 12:00+00', '2026-11-16 10:00+00'),
    (1012, 4, 2, 'payroll', 'P2', 'resolved', '2026-11-13 09:10+00', '2026-11-13 17:30+00'),
    (1013, 5, 1, 'network', 'P3', 'resolved', '2026-11-16 10:00+00', '2026-11-17 09:40+00'),
    (1014, 3, 4, 'hardware', 'P2', 'resolved', '2026-11-17 08:30+00', '2026-11-17 16:50+00'),
    (1015, 1, 1, 'network', 'P1', 'in_progress', '2026-11-26 07:05+00', NULL),
    (1016, 4, 3, 'access', 'P3', 'in_progress', '2026-11-26 11:20+00', NULL),
    (1017, 3, NULL, 'payroll', 'P2', 'open', '2026-11-27 09:00+00', NULL),
    (1018, 5, 4, 'hardware', 'P1', 'open', '2026-11-27 10:30+00', NULL),
    (1019, 2, NULL, 'general', 'P4', 'open', '2026-11-28 15:10+00', NULL),
    (1020, 1, 2, 'access', 'P3', 'open', '2026-11-29 08:45+00', NULL);
