from decimal import Decimal
from pathlib import Path

from archaeology.copybook import ddl, decode, parse, zoned
from archaeology.jcl import lineage, steps

FX = Path(__file__).resolve().parent / "fixtures"


def test_layout_offsets_and_lengths():
    r = parse(FX / "PMORDREC.cpy")
    names = {c.name: c for c in r.children}
    assert (names["ORD-AMOUNT"].offset, names["ORD-AMOUNT"].size) == (9, 9)
    assert names["ORD-TAX"].size == 4                          # S9(5)V99 COMP-3 -> 7 digits -> 4 bytes
    assert names["ORD-LINES"].size == 9 and names["ORD-LINES"].occurs == 2
    assert names["ORD-DATE-PARTS"].offset == names["ORD-DATE"].offset == 40
    assert names["ORD-COUNT"].size == 2 and r.size == 52
    assert names["ORD-STATUS"].conditions == {"ORD-OPEN": "'O'", "ORD-CLOSED": "'C'"}


def test_decode_ascii_record_with_overpunch_and_packed():
    rec = parse(FX / "PMORDREC.cpy")
    raw = b"00004711O00012345}" + bytes.fromhex("0001234C") + b"002SKU001001SKU0022026-11-30" + (7).to_bytes(2, "big")
    d = decode(raw, rec)
    assert d["ORD-AMOUNT"] == Decimal("-1234.50") and d["ORD-TAX"] == Decimal("12.34")
    assert d["LINE-SKU[2]"] == "SKU002" and d["ORD-DATE"] == "2026-11-30" and d["ORD-COUNT"] == 7


def test_ebcdic_record():
    rec = parse(FX / "PMORDREC.cpy")
    raw = "00004711C0000123".encode("cp037") + bytes([0xF4, 0xC5]) + bytes.fromhex("0000000C") + "003SKU001004SKU0022026-11-30".encode("cp037") + b"\x00\x01"
    d = decode(raw, rec, "cp037")                              # 0xC5 = zone C (positive), digit 5
    assert d["ORD-STATUS"] == "C" and d["ORD-AMOUNT"] == Decimal("123.45") and d["LINE-QTY[2]"] == 4


def test_zoned_signs():
    assert zoned("00000001940{", 2) == Decimal("194.00") and zoned("0000000123J", 2) == Decimal("-12.31")


def test_ddl():
    sql = ddl(parse(FX / "PMORDREC.cpy"), "pm.orders")
    assert "ord_amount numeric(9,2)" in sql and "line_qty integer[]" in sql and "filler" not in sql


def test_jcl_lineage():
    assert [s["program"] for s in steps(FX / "PMNIGHT.jcl")] == ["PMORD01B"]
    rows = {r["dd"]: r for r in lineage(FX / "PMNIGHT.jcl", FX)}
    assert rows["ORDIN"]["direction"] == "reads" and rows["ORDOUT"]["direction"] == "writes"
    assert rows["ORDOUT"]["dataset"] == "PM.ORDERS.POSTED"
