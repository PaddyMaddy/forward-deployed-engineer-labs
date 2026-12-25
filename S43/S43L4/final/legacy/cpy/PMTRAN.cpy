      *> Interest transaction written by the batch (150 bytes)
       01  TRN-RECORD.
           05  TRN-ID                   PIC X(16).
           05  TRN-TYPE-CD              PIC X(02).
           05  TRN-CAT-CD               PIC 9(04).
           05  TRN-SOURCE               PIC X(10).
           05  TRN-DESC                 PIC X(40).
           05  TRN-AMT                  PIC S9(09)V99.
           05  TRN-CARD-NUM             PIC X(16).
           05  TRN-ACCT-ID              PIC 9(11).
           05  TRN-PROC-TS              PIC X(26).
           05  FILLER                   PIC X(14).
