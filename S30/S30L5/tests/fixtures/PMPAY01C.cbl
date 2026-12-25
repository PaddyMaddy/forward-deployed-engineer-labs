      ******************************************************************
      * PMPAY01C: PaddyMaddy sample CICS program for the tests (ours).
      ******************************************************************
       IDENTIFICATION DIVISION.
       PROGRAM-ID. PMPAY01C.
       ENVIRONMENT DIVISION.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-PGM-BACK            PIC X(08) VALUE 'PMMENU0C'.
       01  WS-DAILY-LIMIT         PIC S9(7)V99 VALUE 25000.00.
       01  WS-MSG                 PIC X(40) VALUE SPACES.
       COPY PMPAYREC.
       PROCEDURE DIVISION.
       0000-MAIN.
           EXEC CICS READ DATASET('PAYFILE')
                INTO(PAY-RECORD) RIDFLD(PAY-ID)
           END-EXEC
           PERFORM 1000-CHECK-LIMIT
           EXEC CICS LINK PROGRAM('PMAUDT0C')
                COMMAREA(PAY-RECORD)
           END-EXEC
           EXEC CICS XCTL PROGRAM(WS-PGM-BACK)
           END-EXEC
           GOBACK.
      *
      *
      *
      *
      *
       1000-CHECK-LIMIT.
           IF PAY-AMOUNT > WS-DAILY-LIMIT
              MOVE 'PAYMENT ABOVE DAILY LIMIT' TO WS-MSG
              MOVE 'R' TO PAY-STATUS
           END-IF.
