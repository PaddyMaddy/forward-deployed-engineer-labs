      *> Transaction-category balance per account, type, category
      *> (same field layout as CardDemo TCATBAL, 50 bytes)
       01  TCB-RECORD.
           05  TCB-KEY.
               10  TCB-ACCT-ID          PIC 9(11).
               10  TCB-TYPE-CD          PIC X(02).
               10  TCB-CAT-CD           PIC 9(04).
           05  TCB-BAL                  PIC S9(09)V99.
           05  FILLER                   PIC X(22).
