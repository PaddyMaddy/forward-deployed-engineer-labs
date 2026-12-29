      ******************************************************************
      * LOADKSDS: load CardDemo ASCII extracts into indexed files (the
      * GnuCOBOL stand-in for VSAM KSDS clusters) and unload them again.
      * PaddyMaddy course code.
      *   LOADKSDS ACCT|XREF|TCAT|DISC   INFILE (line sequential) -> KSDS
      *   LOADKSDS TRAN                  create an empty TRANFILE KSDS
      *   LOADKSDS UACC|UTCB             KSDS -> OUTFILE (line sequential)
      * DD names come from environment variables DD_<name>.
      ******************************************************************
       IDENTIFICATION DIVISION.
       PROGRAM-ID. LOADKSDS.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT IN-FILE ASSIGN TO INFILE
                  ORGANIZATION IS LINE SEQUENTIAL
                  FILE STATUS IS WS-IN-STATUS.
           SELECT OUT-FILE ASSIGN TO OUTFILE
                  ORGANIZATION IS LINE SEQUENTIAL
                  FILE STATUS IS WS-IN-STATUS.
           SELECT ACCT-FILE ASSIGN TO ACCTFILE
                  ORGANIZATION IS INDEXED ACCESS MODE IS SEQUENTIAL
                  RECORD KEY IS ACCT-KEY FILE STATUS IS WS-OUT-STATUS.
           SELECT XREF-FILE ASSIGN TO XREFFILE
                  ORGANIZATION IS INDEXED ACCESS MODE IS SEQUENTIAL
                  RECORD KEY IS XREF-KEY
                  ALTERNATE RECORD KEY IS XREF-ACCT WITH DUPLICATES
                  FILE STATUS IS WS-OUT-STATUS.
           SELECT TCAT-FILE ASSIGN TO TCATBALF
                  ORGANIZATION IS INDEXED ACCESS MODE IS SEQUENTIAL
                  RECORD KEY IS TCAT-KEY FILE STATUS IS WS-OUT-STATUS.
           SELECT DISC-FILE ASSIGN TO DISCGRP
                  ORGANIZATION IS INDEXED ACCESS MODE IS SEQUENTIAL
                  RECORD KEY IS DISC-KEY FILE STATUS IS WS-OUT-STATUS.
           SELECT TRAN-FILE ASSIGN TO TRANFILE
                  ORGANIZATION IS INDEXED ACCESS MODE IS SEQUENTIAL
                  RECORD KEY IS TRAN-KEY FILE STATUS IS WS-OUT-STATUS.
       DATA DIVISION.
       FILE SECTION.
       FD  IN-FILE.
       01  IN-REC                 PIC X(350).
       FD  OUT-FILE.
       01  OUT-REC                PIC X(300).
       FD  ACCT-FILE.
       01  ACCT-REC.
           05 ACCT-KEY            PIC X(11).
           05 FILLER              PIC X(289).
       FD  XREF-FILE.
       01  XREF-REC.
           05 XREF-KEY            PIC X(16).
           05 FILLER              PIC X(09).
           05 XREF-ACCT           PIC X(11).
           05 FILLER              PIC X(14).
       FD  TCAT-FILE.
       01  TCAT-REC.
           05 TCAT-KEY            PIC X(17).
           05 FILLER              PIC X(33).
       FD  DISC-FILE.
       01  DISC-REC.
           05 DISC-KEY            PIC X(16).
           05 FILLER              PIC X(34).
       FD  TRAN-FILE.
       01  TRAN-REC.
           05 TRAN-KEY            PIC X(16).
           05 FILLER              PIC X(334).
       WORKING-STORAGE SECTION.
       01  WS-KIND                PIC X(4).
       01  WS-IN-STATUS           PIC XX.
       01  WS-OUT-STATUS          PIC XX.
       01  WS-COUNT               PIC 9(6) VALUE 0.
       01  WS-EOF                 PIC X VALUE 'N'.
       PROCEDURE DIVISION.
           ACCEPT WS-KIND FROM ARGUMENT-VALUE
           EVALUATE WS-KIND
             WHEN 'ACCT' OPEN OUTPUT ACCT-FILE
             WHEN 'XREF' OPEN OUTPUT XREF-FILE
             WHEN 'TCAT' OPEN OUTPUT TCAT-FILE
             WHEN 'DISC' OPEN OUTPUT DISC-FILE
             WHEN 'TRAN' OPEN OUTPUT TRAN-FILE
                         CLOSE TRAN-FILE
                         DISPLAY 'LOADKSDS TRAN: EMPTY FILE CREATED'
                         STOP RUN
             WHEN 'UACC' PERFORM 3000-UNLOAD-ACCT
                         STOP RUN
             WHEN 'UTCB' PERFORM 4000-UNLOAD-TCAT
                         STOP RUN
             WHEN OTHER  DISPLAY 'USAGE: LOADKSDS ACCT|XREF|TCAT|DISC|'
                                 'TRAN|UACC|UTCB'
                         MOVE 8 TO RETURN-CODE
                         STOP RUN
           END-EVALUATE
           OPEN INPUT IN-FILE
           PERFORM UNTIL WS-EOF = 'Y'
             READ IN-FILE
               AT END MOVE 'Y' TO WS-EOF
               NOT AT END PERFORM 1000-WRITE
             END-READ
           END-PERFORM
           CLOSE IN-FILE
           EVALUATE WS-KIND
             WHEN 'ACCT' CLOSE ACCT-FILE
             WHEN 'XREF' CLOSE XREF-FILE
             WHEN 'TCAT' CLOSE TCAT-FILE
             WHEN 'DISC' CLOSE DISC-FILE
           END-EVALUATE
           DISPLAY 'LOADKSDS ' WS-KIND ': ' WS-COUNT ' RECORDS LOADED'
           STOP RUN.
       1000-WRITE.
           EVALUATE WS-KIND
             WHEN 'ACCT' MOVE IN-REC TO ACCT-REC WRITE ACCT-REC
             WHEN 'XREF' MOVE IN-REC TO XREF-REC WRITE XREF-REC
             WHEN 'TCAT' MOVE IN-REC TO TCAT-REC WRITE TCAT-REC
             WHEN 'DISC' MOVE IN-REC TO DISC-REC WRITE DISC-REC
           END-EVALUATE
           IF WS-OUT-STATUS NOT = '00'
              DISPLAY 'WRITE FAILED, STATUS ' WS-OUT-STATUS
                      ' KEY ' IN-REC(1:17)
              MOVE 12 TO RETURN-CODE
              STOP RUN
           END-IF
           ADD 1 TO WS-COUNT.
       3000-UNLOAD-ACCT.
           OPEN INPUT ACCT-FILE OUTPUT OUT-FILE
           PERFORM UNTIL WS-EOF = 'Y'
             READ ACCT-FILE NEXT
               AT END MOVE 'Y' TO WS-EOF
               NOT AT END MOVE ACCT-REC TO OUT-REC
                          WRITE OUT-REC
                          ADD 1 TO WS-COUNT
             END-READ
           END-PERFORM
           CLOSE ACCT-FILE OUT-FILE
           DISPLAY 'LOADKSDS UACC: ' WS-COUNT ' RECORDS UNLOADED'.
       4000-UNLOAD-TCAT.
           OPEN INPUT TCAT-FILE OUTPUT OUT-FILE
           PERFORM UNTIL WS-EOF = 'Y'
             READ TCAT-FILE NEXT
               AT END MOVE 'Y' TO WS-EOF
               NOT AT END MOVE TCAT-REC TO OUT-REC
                          WRITE OUT-REC
                          ADD 1 TO WS-COUNT
             END-READ
           END-PERFORM
           CLOSE TCAT-FILE OUT-FILE
           DISPLAY 'LOADKSDS UTCB: ' WS-COUNT ' RECORDS UNLOADED'.
