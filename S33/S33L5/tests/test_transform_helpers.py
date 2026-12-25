from pathlib import Path

from verify_extracted_rules import verify
from vmware.plan_waves import plan

HERE = Path(__file__).resolve().parents[1]
FX = Path(__file__).resolve().parent / "fixtures"


def test_vmware_waves_follow_dependencies():
    apps, waves, retire = plan(HERE / "vmware" / "rvtools_vinfo_sample.csv")
    assert waves[0] == ["identity", "vendor-master"] and waves[1] == ["customer-portal", "invoice-approval", "ticket-bot"]
    assert retire == ["pm-fax-01 (fax-gateway)"] and len(apps["customer-portal"]) == 3


def test_rule_verification(tmp_path):
    csv_file = tmp_path / "r.csv"
    csv_file.write_text("rule_id,statement,file,start,end\n"
                        "R1,Reject with 'PAYMENT ABOVE DAILY LIMIT' when `PAY-AMOUNT` exceeds `WS-DAILY-LIMIT`,PMPAY01C.cbl,30,34\n"
                        "R2,Send 'EMAIL CONFIRMATION' to the customer,PMPAY01C.cbl,30,34\n")
    assert [s for _, s, _ in verify(csv_file, FX)] == ["VERIFIED", "UNSUPPORTED"]
