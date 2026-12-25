       IDENTIFICATION DIVISION.
       PROGRAM-ID. PAYCALC.
      * fixture for the inventory tests (not a real program)
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT PAY-FILE ASSIGN TO PAYFILE.
       DATA DIVISION.
       FILE SECTION.
       FD  PAY-FILE.
       COPY PAYREC.
       WORKING-STORAGE SECTION.
       COPY COMMON1.
       PROCEDURE DIVISION.
           CALL 'DATEUTIL' USING WS-DATE.
           STOP RUN.
