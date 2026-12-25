-- The legacy customer master, as it came from an old system: fixed-width habits kept in the column types.
CREATE SCHEMA legacy;
CREATE TABLE legacy.custmast (
    cust_no     char(10) PRIMARY KEY,      -- zero-filled
    cust_nm     char(35) NOT NULL,         -- upper case, space padded
    stat_cd     char(1)  NOT NULL,         -- A active, S on hold, C closed
    cr_lmt_cts  bigint   NOT NULL,         -- credit limit in cents
    open_dt     char(8)  NOT NULL          -- YYYYMMDD
);
ALTER TABLE legacy.custmast REPLICA IDENTITY FULL;   -- updates and deletes carry the old row (Debezium "before")
INSERT INTO legacy.custmast VALUES
 ('0001000100', 'PADDYMADDY RETAIL (SAMPLE)', 'A', 5000000, '20240304'),
 ('0001000101', 'ACME RETAIL (SAMPLE)',       'S', 4000000, '20231120'),
 ('0001000102', 'NORDIC PARTS (SAMPLE)',      'A', 2500000, '20220601'),
 ('0001000103', 'OLD LEDGER TRADERS (SAMPLE)','C', 0,       '20150112');
