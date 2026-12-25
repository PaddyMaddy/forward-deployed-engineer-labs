      *> Disclosure group: annual rate per account group,
      *> type and category (layout as CardDemo DISCGRP, 50 bytes)
       01  DSG-RECORD.
           05  DSG-KEY.
               10  DSG-GROUP-ID         PIC X(10).
               10  DSG-TYPE-CD          PIC X(02).
               10  DSG-CAT-CD           PIC 9(04).
           05  DSG-INT-RATE             PIC S9(04)V99.
           05  FILLER                   PIC X(28).
