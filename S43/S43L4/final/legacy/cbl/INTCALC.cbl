       IDENTIFICATION DIVISION.
       PROGRAM-ID. INTCALC.
      *> -------------------------------------------------------------
      *> Monthly interest batch for card accounts.
      *> Lab rebuild (PaddyMaddy) of the interest-calculation rules of
      *> the card-operations system, written for GnuCOBOL 3.2.
      *> Rules (see docs/06-business-rules-INTCALC.md):
      *>  BR-1 interest = category balance * annual rate / 1200,
      *>       stored WITHOUT ROUNDED: truncated to 2 decimals
      *>  BR-2 rate looked up by account group + type + category;
      *>       no row for the group -> use group 'DEFAULT'
      *>  BR-3 a rate of zero writes no transaction
      *>  BR-4 one interest transaction per category: type 01, cat 05,
      *>       source 'System', id = run date + 6-digit sequence
      *>  BR-5 account balance += total interest; cycle credit and
      *>       debit set to zero (only for accounts that had balances)
      *> Files are named by environment variables (DD_TCATBAL ...),
      *> the GnuCOBOL equivalent of JCL DD statements.
      *> -------------------------------------------------------------
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT TCATBAL-FILE ASSIGN TO TCATBAL
               ORGANIZATION IS LINE SEQUENTIAL
               FILE STATUS IS WS-TCB-STATUS.
           SELECT DISCGRP-FILE ASSIGN TO DISCGRP
               ORGANIZATION IS LINE SEQUENTIAL
               FILE STATUS IS WS-DSG-STATUS.
           SELECT ACCT-IN ASSIGN TO ACCTIN
               ORGANIZATION IS LINE SEQUENTIAL
               FILE STATUS IS WS-ACI-STATUS.
           SELECT ACCT-OUT ASSIGN TO ACCTOUT
               ORGANIZATION IS LINE SEQUENTIAL
               FILE STATUS IS WS-ACO-STATUS.
           SELECT TRAN-OUT ASSIGN TO TRANOUT
               ORGANIZATION IS LINE SEQUENTIAL
               FILE STATUS IS WS-TRN-STATUS.
       DATA DIVISION.
       FILE SECTION.
       FD  TCATBAL-FILE.
       COPY PMTCBAL.
       FD  DISCGRP-FILE.
       COPY PMDISGRP.
       FD  ACCT-IN.
       COPY PMACCT.
       FD  ACCT-OUT.
       01  ACC-OUT-RECORD               PIC X(100).
       FD  TRAN-OUT.
       COPY PMTRAN.
       WORKING-STORAGE SECTION.
       01  WS-FILE-STATUS.
           05  WS-TCB-STATUS            PIC X(02).
           05  WS-DSG-STATUS            PIC X(02).
           05  WS-ACI-STATUS            PIC X(02).
           05  WS-ACO-STATUS            PIC X(02).
           05  WS-TRN-STATUS            PIC X(02).
       01  WS-PARM-DATE                 PIC X(10) VALUE SPACES.
       01  WS-FLAGS.
           05  WS-EOF-TCB               PIC X VALUE 'N'.
           05  WS-EOF-ACC               PIC X VALUE 'N'.
           05  WS-EOF-DSG               PIC X VALUE 'N'.
           05  WS-TOUCHED               PIC X VALUE 'N'.
           05  WS-FOUND                 PIC X VALUE 'N'.
       01  WS-DISC-TABLE.
           05  WS-DISC-COUNT            PIC 9(04) VALUE 0.
           05  WS-DISC-ENTRY OCCURS 500 TIMES.
               10  WS-D-KEY             PIC X(16).
               10  WS-D-RATE            PIC S9(04)V99.
       01  WS-DX                        PIC 9(04).
       01  WS-LOOKUP-KEY.
           05  WS-L-GROUP               PIC X(10).
           05  WS-L-TYPE                PIC X(02).
           05  WS-L-CAT                 PIC 9(04).
       01  WS-RATE                      PIC S9(04)V99.
       01  WS-MONTHLY-INT               PIC S9(09)V99.
       01  WS-TOTAL-INT                 PIC S9(09)V99.
       01  WS-GRAND-TOTAL               PIC S9(11)V99 VALUE 0.
       01  WS-TRAN-SUFFIX               PIC 9(06) VALUE 0.
       01  WS-COUNTS.
           05  WS-CNT-TCB               PIC 9(07) VALUE 0.
           05  WS-CNT-TRN               PIC 9(07) VALUE 0.
           05  WS-CNT-ACC               PIC 9(07) VALUE 0.
           05  WS-CNT-UPD               PIC 9(07) VALUE 0.
           05  WS-CNT-DEFAULT           PIC 9(07) VALUE 0.
           05  WS-CNT-ORPHAN            PIC 9(07) VALUE 0.
       01  WS-NOW                       PIC X(21).
       01  WS-TS                        PIC X(26).
       01  WS-SHOW-AMT                  PIC -(10)9.99.
       PROCEDURE DIVISION.
       0000-MAIN.
           ACCEPT WS-PARM-DATE FROM ARGUMENT-VALUE
           IF WS-PARM-DATE = SPACES
               DISPLAY 'INTCALC: run date missing (YYYY-MM-DD)'
               MOVE 16 TO RETURN-CODE
               STOP RUN
           END-IF
           PERFORM 1000-LOAD-DISCLOSURE
           OPEN INPUT TCATBAL-FILE ACCT-IN
                OUTPUT ACCT-OUT TRAN-OUT
           IF WS-TCB-STATUS NOT = '00' OR WS-ACI-STATUS NOT = '00'
               DISPLAY 'INTCALC: cannot open input, status '
                       WS-TCB-STATUS ' ' WS-ACI-STATUS
               MOVE 12 TO RETURN-CODE
               STOP RUN
           END-IF
           PERFORM 0100-TIMESTAMP
           PERFORM 2100-READ-ACCOUNT
           PERFORM 2000-READ-TCB
           PERFORM UNTIL WS-EOF-ACC = 'Y'
               MOVE 0 TO WS-TOTAL-INT
               MOVE 'N' TO WS-TOUCHED
               PERFORM UNTIL WS-EOF-TCB = 'Y'
                          OR TCB-ACCT-ID > ACC-ID
                   IF TCB-ACCT-ID = ACC-ID
                       MOVE 'Y' TO WS-TOUCHED
                       PERFORM 3000-PROCESS-CATEGORY
                   ELSE
                       ADD 1 TO WS-CNT-ORPHAN
                       DISPLAY 'INTCALC: no account for balance row '
                               TCB-ACCT-ID
                   END-IF
                   PERFORM 2000-READ-TCB
               END-PERFORM
               IF WS-TOUCHED = 'Y'
                   ADD WS-TOTAL-INT TO ACC-CURR-BAL
                   MOVE 0 TO ACC-CYC-CREDIT ACC-CYC-DEBIT
                   ADD 1 TO WS-CNT-UPD
               END-IF
               WRITE ACC-OUT-RECORD FROM ACC-RECORD
               PERFORM 2100-READ-ACCOUNT
           END-PERFORM
           PERFORM UNTIL WS-EOF-TCB = 'Y'
               ADD 1 TO WS-CNT-ORPHAN
               DISPLAY 'INTCALC: no account for balance row '
                       TCB-ACCT-ID
               PERFORM 2000-READ-TCB
           END-PERFORM
           CLOSE TCATBAL-FILE ACCT-IN ACCT-OUT TRAN-OUT
           MOVE WS-GRAND-TOTAL TO WS-SHOW-AMT
           DISPLAY 'INTCALC run date      : ' WS-PARM-DATE
           DISPLAY 'balance rows read     : ' WS-CNT-TCB
           DISPLAY 'accounts read/updated : ' WS-CNT-ACC '/' WS-CNT-UPD
           DISPLAY 'interest transactions : ' WS-CNT-TRN
           DISPLAY 'DEFAULT rate used     : ' WS-CNT-DEFAULT
           DISPLAY 'orphan balance rows   : ' WS-CNT-ORPHAN
           DISPLAY 'total interest posted : ' WS-SHOW-AMT
           MOVE 0 TO RETURN-CODE
           STOP RUN.

       0100-TIMESTAMP.
           MOVE FUNCTION CURRENT-DATE TO WS-NOW
           STRING WS-NOW(1:4) '-' WS-NOW(5:2) '-' WS-NOW(7:2) '-'
                  WS-NOW(9:2) '.' WS-NOW(11:2) '.' WS-NOW(13:2) '.'
                  WS-NOW(15:2) '0000'
                  DELIMITED BY SIZE INTO WS-TS
           END-STRING.

       1000-LOAD-DISCLOSURE.
           OPEN INPUT DISCGRP-FILE
           IF WS-DSG-STATUS NOT = '00'
               DISPLAY 'INTCALC: cannot open DISCGRP, status '
                       WS-DSG-STATUS
               MOVE 12 TO RETURN-CODE
               STOP RUN
           END-IF
           PERFORM UNTIL WS-EOF-DSG = 'Y'
               READ DISCGRP-FILE
                   AT END MOVE 'Y' TO WS-EOF-DSG
                   NOT AT END
                       ADD 1 TO WS-DISC-COUNT
                       MOVE DSG-KEY TO WS-D-KEY (WS-DISC-COUNT)
                       MOVE DSG-INT-RATE TO WS-D-RATE (WS-DISC-COUNT)
               END-READ
           END-PERFORM
           CLOSE DISCGRP-FILE.

       2000-READ-TCB.
           READ TCATBAL-FILE
               AT END MOVE 'Y' TO WS-EOF-TCB
               NOT AT END ADD 1 TO WS-CNT-TCB
           END-READ.

       2100-READ-ACCOUNT.
           READ ACCT-IN
               AT END MOVE 'Y' TO WS-EOF-ACC
               NOT AT END ADD 1 TO WS-CNT-ACC
           END-READ.

       3000-PROCESS-CATEGORY.
           MOVE ACC-GROUP-ID TO WS-L-GROUP
           MOVE TCB-TYPE-CD  TO WS-L-TYPE
           MOVE TCB-CAT-CD   TO WS-L-CAT
           PERFORM 3100-FIND-RATE
           IF WS-FOUND = 'N'
               MOVE 'DEFAULT' TO WS-L-GROUP
               PERFORM 3100-FIND-RATE
               IF WS-FOUND = 'N'
                   DISPLAY 'INTCALC: no DEFAULT rate for ' WS-LOOKUP-KEY
                   MOVE 12 TO RETURN-CODE
                   STOP RUN
               END-IF
               ADD 1 TO WS-CNT-DEFAULT
           END-IF
           IF WS-RATE NOT = 0
               COMPUTE WS-MONTHLY-INT = (TCB-BAL * WS-RATE) / 1200
               ADD WS-MONTHLY-INT TO WS-TOTAL-INT
               ADD WS-MONTHLY-INT TO WS-GRAND-TOTAL
               PERFORM 3200-WRITE-TRAN
           END-IF.

       3100-FIND-RATE.
           MOVE 'N' TO WS-FOUND
           PERFORM VARYING WS-DX FROM 1 BY 1
                   UNTIL WS-DX > WS-DISC-COUNT OR WS-FOUND = 'Y'
               IF WS-D-KEY (WS-DX) = WS-LOOKUP-KEY
                   MOVE 'Y' TO WS-FOUND
                   MOVE WS-D-RATE (WS-DX) TO WS-RATE
               END-IF
           END-PERFORM.

       3200-WRITE-TRAN.
           ADD 1 TO WS-TRAN-SUFFIX
           MOVE SPACES TO TRN-RECORD
           STRING WS-PARM-DATE WS-TRAN-SUFFIX
               DELIMITED BY SIZE INTO TRN-ID
           END-STRING
           MOVE '01'     TO TRN-TYPE-CD
           MOVE 5        TO TRN-CAT-CD
           MOVE 'System' TO TRN-SOURCE
           STRING 'Int. for a/c ' ACC-ID
               DELIMITED BY SIZE INTO TRN-DESC
           END-STRING
           MOVE WS-MONTHLY-INT TO TRN-AMT
           MOVE ACC-CARD-NUM   TO TRN-CARD-NUM
           MOVE ACC-ID         TO TRN-ACCT-ID
           MOVE WS-TS          TO TRN-PROC-TS
           WRITE TRN-RECORD
           ADD 1 TO WS-CNT-TRN.
