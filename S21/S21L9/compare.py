"""Run the 8 questions through the single agent and the multi-agent system; compare accuracy, LLM calls, tokens, time."""
import json
import time
from pathlib import Path

import multi_agent
import single_agent

QS = json.loads((Path(__file__).parent / "data" / "questions.json").read_text())


def correct(answer, expect):
    return all(e in answer for e in (expect if isinstance(expect, list) else [expect]))


def run(name, ask):
    rows, t0 = [], time.perf_counter()
    for item in QS:
        r = ask(item["q"])
        rows.append((item["q"], correct(r["answer"], item["expect"]), r["llm_calls"], r["tokens"]))
    return name, rows, (time.perf_counter() - t0) * 1000


if __name__ == "__main__":
    results = [run("single agent", single_agent.ask), run("multi-agent (A2A)", multi_agent.ask)]
    print(f"{'question':<62} {'single':>10} {'multi':>10}")
    for i, item in enumerate(QS):
        cells = [f"{'OK' if r[1][i][1] else 'MISS'} {r[1][i][2]}c" for r in results]
        print(f"{item['q'][:61]:<62} {cells[0]:>10} {cells[1]:>10}")
    print("(c = LLM calls for that question)")
    for name, rows, ms in results:
        print(f"{name:<18} correct {sum(r[1] for r in rows)}/{len(rows)}  LLM calls {sum(r[2] for r in rows):>3}  "
              f"tokens {sum(r[3] for r in rows):>5}  wall time {ms:.0f} ms (offline model)")
    print("\nCross-domain answer (multi-agent):", multi_agent.ask(QS[-1]["q"])["answer"])
