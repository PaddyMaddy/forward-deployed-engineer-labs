      ******************************************************************
      * PMSTMT1B: PaddyMaddy sample batch program (ours) showing the
      * four divisions, a copybook, a sequential file and a report.
      ******************************************************************
       IDENTIFICATION DIVISION.
       PROGRAM-ID. PMSTMT1B.
       AUTHOR. PADDYMADDY.
      *----------------------------------------------------------------
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT ACCT-IN ASSIGN TO ACCTIN
                  ORGANIZATION IS LINE SEQUENTIAL
                  FILE STATUS IS WS-STATUS.
      *----------------------------------------------------------------
       DATA DIVISION.
       FILE SECTION.
       FD  ACCT-IN.
       COPY PMACCT.
       WORKING-STORAGE SECTION.
       01  WS-STATUS              PIC XX.
       01  WS-EOF                 PIC X VALUE 'N'.
           88  END-OF-FILE        VALUE 'Y'.
       01  WS-TOTALS.
           05  WS-COUNT           PIC 9(5)       VALUE 0.
           05  WS-TOTAL-BAL       PIC S9(11)V99  VALUE 0.
           05  WS-OVER-LIMIT      PIC 9(5)       VALUE 0.
       01  WS-EDIT-BAL            PIC -ZZZ,ZZZ,ZZ9.99.
      *----------------------------------------------------------------
       PROCEDURE DIVISION.
       0000-MAIN.
           OPEN INPUT ACCT-IN
           IF WS-STATUS NOT = '00'
              DISPLAY 'OPEN FAILED, FILE STATUS ' WS-STATUS
              MOVE 12 TO RETURN-CODE
              STOP RUN
           END-IF
           PERFORM 1000-READ
           PERFORM 2000-PROCESS UNTIL END-OF-FILE
           CLOSE ACCT-IN
           PERFORM 9000-REPORT
           IF WS-OVER-LIMIT > 0
              MOVE 4 TO RETURN-CODE
           END-IF
           STOP RUN.
       1000-READ.
           READ ACCT-IN
               AT END SET END-OF-FILE TO TRUE
           END-READ.
       2000-PROCESS.
           ADD 1 TO WS-COUNT
           ADD PM-ACCT-BAL TO WS-TOTAL-BAL
           IF PM-ACCT-BAL > PM-ACCT-LIMIT
              ADD 1 TO WS-OVER-LIMIT
              MOVE PM-ACCT-BAL TO WS-EDIT-BAL
              DISPLAY 'OVER LIMIT: ' PM-ACCT-ID ' ' PM-ACCT-NAME
                      ' BALANCE ' WS-EDIT-BAL
           END-IF
           PERFORM 1000-READ.
       9000-REPORT.
           MOVE WS-TOTAL-BAL TO WS-EDIT-BAL
           DISPLAY 'ACCOUNTS READ   : ' WS-COUNT
           DISPLAY 'TOTAL BALANCE   : ' WS-EDIT-BAL
           DISPLAY 'OVER LIMIT      : ' WS-OVER-LIMIT.
