      * PMORDREC: PaddyMaddy sample order record for the tests (ours)
       01  ORDER-RECORD.
           05  ORD-ID                PIC 9(8).
           05  ORD-STATUS            PIC X(01).
               88  ORD-OPEN          VALUE 'O'.
               88  ORD-CLOSED        VALUE 'C'.
           05  ORD-AMOUNT            PIC S9(7)V99.
           05  ORD-TAX               PIC S9(5)V99 COMP-3.
           05  ORD-LINES             OCCURS 2 TIMES.
               10  LINE-QTY          PIC 9(3).
               10  LINE-SKU          PIC X(6).
           05  ORD-DATE              PIC X(10).
           05  ORD-DATE-PARTS REDEFINES ORD-DATE.
               10  ORD-YYYY          PIC X(4).
               10  FILLER            PIC X(6).
           05  ORD-COUNT             PIC 9(4) COMP.
