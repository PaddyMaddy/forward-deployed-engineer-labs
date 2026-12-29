# Batch vs CICS: the same account data, two ways of working

| | Batch (e.g. CBACT01C, CBTRN02C) | Online CICS (e.g. COACTVWC, COSGN00C) |
|---|---|---|
| Started by | JCL submitted to JES (scheduler, operator or another job) | A user typing a 4-character transaction id on a 3270 screen |
| Runs | From first record to last, then ends with a return code (0, 4, 8, 12, 16) | Milliseconds per screen interaction; pseudo-conversational: ends after every SEND MAP |
| Files | SELECT ... ASSIGN TO <DD name>; the DD statement in JCL names the dataset | EXEC CICS READ / WRITE / REWRITE FILE(...); files are defined to CICS (CSD) |
| Screens | None (reports go to SYSOUT or datasets) | BMS maps: EXEC CICS SEND MAP / RECEIVE MAP |
| State | Working storage lives for the whole run | Kept in the COMMAREA passed with RETURN TRANSID(...) COMMAREA(...) |
| Errors | File status checks, abend (CEE3ABD), return code to JCL COND/IF logic | RESP codes, HANDLE ABEND, the user sees a message on the screen |
| Where to see it on z/OS | ISPF editor (=2), SDSF job output (ST, ? on the job) | CICS region: CEMT INQUIRE TRANSACTION, CEDF to step through |

Modernization consequence: batch jobs become scheduled jobs or streams (data lineage from JCL); CICS transactions become
APIs or web screens (state in the COMMAREA becomes request/session data).
