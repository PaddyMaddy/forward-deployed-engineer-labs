      ******************************************************************
      * CEE3ABD: stand-in for the z/OS Language Environment abend
      * service, so CardDemo batch programs link and run under
      * GnuCOBOL. PaddyMaddy course code.
      ******************************************************************
       IDENTIFICATION DIVISION.
       PROGRAM-ID. CEE3ABD.
       DATA DIVISION.
       LINKAGE SECTION.
       01  LK-ABCODE              PIC S9(9) BINARY.
       01  LK-TIMING              PIC S9(9) BINARY.
       PROCEDURE DIVISION USING LK-ABCODE LK-TIMING.
           DISPLAY 'CEE3ABD: PROGRAM ABENDED, CODE ' LK-ABCODE
           MOVE 16 TO RETURN-CODE
           STOP RUN.
