"""Write the CRM export exactly as it arrives from Excel on a Windows PC: Windows-1252 bytes, CRLF line ends.

    python data/make_crm_export.py        (run.py and the tests call it when data/crm_export.csv is missing)
"""
from pathlib import Path

ROWS = [
    'account_id,name,state,zip,email,credit_limit,created,last_contact_local',
    'A-1001,Acme Retail (sample),Colorado,80202,AP@Example.com ,"$12,500.00",2024-03-01,2026-11-27 14:05',
    'A-1002,  José Ramírez (sample),TX,73301,jose.ramirez@example.com,"$1,250.50",02/01/2025,2026-11-28 09:30',
    'A-1003,Zoë Hart Design (sample),IL,60601,info@example.com,N/A,06/15/2023,2026-11-20 18:45',
    'A-1004,ZZZ Kite Logistics (sample),WA,98101,ops@example.com,$0.00,2022-11-30,2025-01-15 10:00',
    'A-1005,Blue Harbor Bank (sample),Mass.,2108,-,"$50,000.00",2021-07-19,2026-11-29 08:00',
    'A-1002,Jose Ramirez (sample),TX,73301,JOSE.RAMIREZ@example.com,"$1,250.50",02/01/2025,2026-11-29 11:00',
    'A-1006,Lone Star Foods (sample),Texas,75201,finance@example,"$3,000.00",12/31/2025,2026-11-29 23:50',
    'A-1007,Desert Sun Clinics (sample),AZ,85004,admin@example.com,"$7,500.00",2026-02-30,2026-11-26 07:15',
    ',Prairie Dental Group (sample),TX,73301,x@example.com,$100.00,2026-01-01,2026-11-26 07:15',
]


def write(path: Path = Path(__file__).parent / "crm_export.csv") -> Path:
    path.write_bytes(("\r\n".join(ROWS) + "\r\n").encode("cp1252"))
    return path


if __name__ == "__main__":
    print(write())
