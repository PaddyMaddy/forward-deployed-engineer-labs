import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "scripts"))
import golive_gate  # noqa: E402
import replay_traffic  # noqa: E402


def test_gate_says_no_go_with_open_p2_then_go_when_fixed_or_accepted():
    asyncio.run(replay_traffic.main("shadow"))                       # parity evidence
    decision, reasons, facts = golive_gate.evaluate()
    assert decision == "NO-GO" and facts["uat_pass_rate"] == 0.9 and any("DEF-009" in r for r in reasons)
    decision, reasons, _ = golive_gate.evaluate(accepted={"DEF-009", "DEF-007"})
    assert decision == "GO", reasons
