      *> Card account master (lab layout, 100 bytes; CardDemo's ACCTDATA
      *> has the same money fields plus dates and address data)
       01  ACC-RECORD.
           05  ACC-ID                   PIC 9(11).
           05  ACC-ACTIVE               PIC X(01).
           05  ACC-CURR-BAL             PIC S9(10)V99.
           05  ACC-CREDIT-LIMIT         PIC S9(10)V99.
           05  ACC-CYC-CREDIT           PIC S9(10)V99.
           05  ACC-CYC-DEBIT            PIC S9(10)V99.
           05  ACC-GROUP-ID             PIC X(10).
           05  ACC-CARD-NUM             PIC X(16).
           05  FILLER                   PIC X(14).
