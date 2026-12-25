      ******************************************************************
      * RUNPARM: call a batch program the way z/OS does for
      * EXEC PGM=...,PARM='...': a halfword length, then the text.
      * PaddyMaddy course code.  Usage: RUNPARM CBACT04C 2022071800
      ******************************************************************
       IDENTIFICATION DIVISION.
       PROGRAM-ID. RUNPARM.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-ARGS                PIC X(120).
       01  WS-PGM                 PIC X(8).
       01  WS-TEXT                PIC X(100).
       01  JCL-PARM.
           05  JCL-PARM-LEN       PIC S9(4) COMP.
           05  JCL-PARM-TEXT      PIC X(100).
       PROCEDURE DIVISION.
           ACCEPT WS-ARGS FROM COMMAND-LINE
           UNSTRING WS-ARGS DELIMITED BY ALL SPACE INTO WS-PGM WS-TEXT
           MOVE WS-TEXT TO JCL-PARM-TEXT
           MOVE FUNCTION LENGTH(FUNCTION TRIM(WS-TEXT)) TO JCL-PARM-LEN
           CALL WS-PGM USING JCL-PARM
           DISPLAY 'RUNPARM: ' FUNCTION TRIM(WS-PGM) ' ENDED, RC='
                   RETURN-CODE
           STOP RUN.
