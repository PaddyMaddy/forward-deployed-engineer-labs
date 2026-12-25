"""Run the onboarding jobs from data/jobs.json end to end, approving each email like a human reviewer, then verify them.
python run_jobs.py                  approve every email
python run_jobs.py --reject         reject the email of JOB-2 (the checker then reports it as not done)
python run_jobs.py --reject JOB-4   reject the email of another job, for example one you added"""
import argparse
import json
from pathlib import Path

from langchain_core.messages import AIMessage
from langgraph.types import Command

import onboarding_tools as ot
from onboarding_agent import build_agent


def run_job(agent, job, approve=True, verbose=True):
    cfg = {"configurable": {"thread_id": job["id"]}}
    state = agent.invoke({"messages": [{"role": "user", "content": job["request"]}]}, cfg)
    while state.get("__interrupt__"):
        req = state["__interrupt__"][0].value["action_requests"][0]
        if verbose:
            print(f"  APPROVAL NEEDED: {req['name']} to {req['args']['to']} -> {'approved' if approve else 'rejected'} by Maddy")
        decision = {"type": "approve"} if approve else {"type": "reject", "message": "Hold the email until HR confirms the start date."}
        state = agent.invoke(Command(resume={"decisions": [decision]}), cfg)
    calls = [c["name"] for m in state["messages"] if isinstance(m, AIMessage) for c in m.tool_calls]
    return state, calls


def main(reject_job=None):
    jobs = json.loads((Path(__file__).parent / "data" / "jobs.json").read_text())
    if reject_job and reject_job not in [job["id"] for job in jobs]:
        raise SystemExit(f"{reject_job} is not in data/jobs.json")
    ot.reset()
    agent = build_agent()
    ok = 0
    for job in jobs:
        print(f"\n{job['id']}: {job['request']}")
        state, calls = run_job(agent, job, approve=job["id"] != reject_job)
        problems = ot.verify(job["request"])
        ok += not problems
        print("  tools:", " -> ".join(calls))
        print("  todos:", ", ".join(f"{t['content']} [{t['status']}]" for t in state.get("todos", [])[:2]), "...")
        print("  agent:", state["messages"][-1].content[:150])
        print("  verify:", "DONE" if not problems else "NOT DONE: " + "; ".join(problems))
    print(f"\n{ok}/{len(jobs)} jobs verified complete")
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--reject", nargs="?", const="JOB-2", metavar="JOB-ID", help="reject the email of this job (JOB-2 when no ID is given)")
    main(ap.parse_args().reject)
