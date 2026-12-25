"""Create the sample input files for the interest batch (Harbor Card Services, sample data, no real people).

    python legacy/make_sample_data.py      -> legacy/data/TCATBAL.dat DISCGRP.dat ACCTDATA.dat
"""
import sys
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from service.records import write_file  # noqa: E402

DATA = Path(__file__).parent / "data"

ACCOUNTS = [  # id, group, balance, limit, cycle credit, cycle debit, card
    (101, "A000000000", "1520.40", "5000", "120.00", "860.25", "4000123412341101"),
    (102, "A000000000", "0", "3000", "0", "0", "4000123412341102"),
    (103, "PLATINUM01", "12890.77", "25000", "500.00", "4410.10", "4000123412341103"),
    (104, "ZEROAPR001", "2300.00", "6000", "0", "300.00", "4000123412341104"),
    (105, "NEWGRP0001", "640.15", "2000", "40.00", "95.50", "4000123412341105"),
    (106, "A000000000", "-85.20", "4000", "85.20", "0", "4000123412341106"),
    (107, "PLATINUM01", "999.99", "15000", "0", "999.99", "4000123412341107"),
    (108, "A000000000", "4410.00", "9000", "10.00", "77.77", "4000123412341108"),
]
TCATBAL = [  # account, type, category, balance  (sorted by account, like the VSAM key)
    (101, "01", 1, "1234.56"), (101, "01", 2, "285.84"),
    (103, "01", 1, "9000.01"), (103, "02", 1, "3890.76"),
    (104, "01", 1, "2300.00"),
    (105, "01", 1, "640.15"),
    (106, "01", 1, "-85.20"),
    (107, "01", 1, "999.99"), (107, "03", 1, "0.01"),
    (108, "01", 1, "3000.00"), (108, "01", 2, "1410.00"),
    (199, "01", 1, "50.00"),                                  # orphan: no account 199
]
DISCGRP = [  # group, type, category, annual rate %
    ("A000000000", "01", 1, "18.99"), ("A000000000", "01", 2, "24.99"), ("A000000000", "02", 1, "27.49"),
    ("PLATINUM01", "01", 1, "12.49"), ("PLATINUM01", "02", 1, "19.99"), ("PLATINUM01", "03", 1, "12.49"),
    ("ZEROAPR001", "01", 1, "0.00"),
    ("DEFAULT", "01", 1, "21.99"), ("DEFAULT", "01", 2, "26.99"), ("DEFAULT", "02", 1, "29.99"), ("DEFAULT", "03", 1, "21.99"),
]


def main() -> None:
    DATA.mkdir(exist_ok=True)
    write_file(DATA / "ACCTDATA.dat", [dict(acct_id=a, active="Y", curr_bal=D(b), credit_limit=D(l), cyc_credit=D(c), cyc_debit=D(d),
                                            group_id=g, card_num=card) for a, g, b, l, c, d, card in ACCOUNTS], "ACCOUNT")
    write_file(DATA / "TCATBAL.dat", [dict(acct_id=a, type_cd=t, cat_cd=c, bal=D(b)) for a, t, c, b in TCATBAL], "TCATBAL")
    write_file(DATA / "DISCGRP.dat", [dict(group_id=g, type_cd=t, cat_cd=c, int_rate=D(r)) for g, t, c, r in DISCGRP], "DISCGRP")
    print(f"wrote {len(ACCOUNTS)} accounts, {len(TCATBAL)} balance rows, {len(DISCGRP)} disclosure rows to {DATA.name}/")


if __name__ == "__main__":
    main()
