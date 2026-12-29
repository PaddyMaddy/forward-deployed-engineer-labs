      ******************************************************************
      * PMACCV0C: PaddyMaddy sample CICS program (ours), shown to compare
      * with batch. Pseudo-conversational: send a screen, end the task,
      * and come back with the COMMAREA when the user presses a key.
      * Needs the CICS translator (z/OS CICS TS); GnuCOBOL cannot run it.
      ******************************************************************
       IDENTIFICATION DIVISION.
       PROGRAM-ID. PMACCV0C.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-RESP                PIC S9(8) COMP.
       COPY PMACCT.
       COPY DFHAID.
       LINKAGE SECTION.
       01  DFHCOMMAREA.
           05  CA-ACCT-ID         PIC 9(06).
       PROCEDURE DIVISION.
       0000-MAIN.
           IF EIBCALEN = 0
              PERFORM 1000-SEND-EMPTY-SCREEN
           ELSE
              EVALUATE EIBAID
                WHEN DFHENTER  PERFORM 2000-SHOW-ACCOUNT
                WHEN DFHPF3
                   EXEC CICS XCTL PROGRAM('PMMENU0C') END-EXEC
                WHEN OTHER     PERFORM 1000-SEND-EMPTY-SCREEN
              END-EVALUATE
           END-IF
           EXEC CICS RETURN TRANSID('PMAV') COMMAREA(DFHCOMMAREA)
                LENGTH(6)
           END-EXEC.
       1000-SEND-EMPTY-SCREEN.
           EXEC CICS SEND MAP('PMACCVM') MAPSET('PMACCVS') ERASE
           END-EXEC.
       2000-SHOW-ACCOUNT.
           EXEC CICS RECEIVE MAP('PMACCVM') MAPSET('PMACCVS')
           END-EXEC
           EXEC CICS READ DATASET('PMACCTF') INTO(PM-ACCT-REC)
                RIDFLD(CA-ACCT-ID) RESP(WS-RESP)
           END-EXEC
           EXEC CICS SEND MAP('PMACCVM') MAPSET('PMACCVS') DATAONLY
           END-EXEC.
