-- A well-meant change made straight in the new database: a teammate "tidies" the specialty labels.
-- Run it during the parallel run to see the comparator catch it before any client does.
update specialty set label = initcap(label);
