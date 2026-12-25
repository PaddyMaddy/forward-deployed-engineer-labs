# A Task-Automation Agent That Picks Tools and Finishes a Job: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Claude Agent SDK, LangGraph, OpenAI Agents SDK, Python, provider SDKs as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Automate a real multi-step job with an agent and make it trustworthy: planning, approvals, limits and an independent check that the job is finished.

## What's inside
| Folder / file | What it is |
|---|---|
| `.env.example` | Placeholders for your own keys (copy to .env) |
| `claude_agent_version.py` | The same job with the Claude Agent SDK (in-process MCP tools, permission callback) |
| `fake_llm.py` | Offline stand-in chat model (RuleChatModel) and get_chat_model() to switch to a real one |
| `mock_servicenow.py` | Local mock ServiceNow Table API |
| `onboarding_agent.py` | create_agent with TodoListMiddleware, HumanInTheLoopMiddleware (send_email) and ToolCallLimitMiddleware |
| `onboarding_tools.py` | Eight tools (ServiceNow account + laptop request, groups, VPN, calendar, outbox) and verify() postconditions |
| `openai_agents_version.py` | The same job with the OpenAI Agents SDK (needs_approval, interruptions) |
| `requirements.txt` | Packages (minimum versions) |
| `run_jobs.py` | Runs the three jobs, approves emails, verifies each job |
| `test_onboarding.py` | Tests: 3/3 jobs, contractor rules, approval before email, rejected email caught, tool refusals, other frameworks |
| `data/` | Three onboarding requests (sample people) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Building a ReAct Agent Loop with Planning", "API, Database and File Tools with Structured JSON Outputs", "Validated Tool Calls, Approvals, Sandboxing and Rollback"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the tools and the agent.
2. Run all three jobs.
3. Run again with --reject and read the checker's verdict. `--reject` alone rejects the email of JOB-2; add a job ID to reject another one, for example `--reject JOB-3`.
4. Run `pytest -q`.
5. Optional: try the OpenAI Agents SDK and Claude Agent SDK versions.

## Expected output
```
JOB-1: Onboard Jordan Lee (sample) as finance analyst starting 12/07/2026, manager Maddy.
  APPROVAL NEEDED: send_email to jordan.sample@paddymaddy.com -> approved by Maddy
  tools: get_role_profile -> write_todos -> create_account -> add_to_groups -> order_laptop -> grant_vpn -> schedule_meeting -> send_email -> write_todos
  todos: Read the role profile [completed], Create the account [completed] ...
  agent: Onboarding of Jordan Lee (sample) (jordan.sample) is complete: account, groups ['all', 'finance'], laptop standard, VPN 365 days, meeting with Maddy o
  verify: DONE

JOB-2: Onboard Alex Rivera (sample) as platform engineer starting 12/14/2026, manager Paddy.
  APPROVAL NEEDED: send_email to alex.sample@paddymaddy.com -> approved by Maddy
  tools: get_role_profile -> write_todos -> create_account -> add_to_groups -> order_laptop -> grant_vpn -> schedule_meeting -> send_email -> write_todos
  todos: Read the role profile [completed], Create the account [completed] ...
  agent: Onboarding of Alex Rivera (sample) (alex.sample) is complete: account, groups ['all', 'it', 'engineering'], laptop developer, VPN 365 days, meeting wi
  verify: DONE

JOB-3: Onboard Taylor Brooks (sample) as contractor starting 12/08/2026, manager Paddy.
  APPROVAL NEEDED: send_email to taylor.sample@paddymaddy.com -> approved by Maddy
  tools: get_role_profile -> write_todos -> create_account -> add_to_groups -> grant_vpn -> schedule_meeting -> send_email -> write_todos
  todos: Read the role profile [completed], Create the account [completed] ...
  agent: Onboarding of Taylor Brooks (sample) (taylor.sample) is complete: account, groups ['all'], no laptop, VPN 90 days, meeting with Paddy on 12/08/2026, w
  verify: DONE

3/3 jobs verified complete
```

## Troubleshooting
- The agent says 'done' but something is missing -> Never trust the summary: verify() checks the systems themselves
- ToolCallLimitMiddleware stops the run early -> Raise run_limit only after checking the agent is not looping

## Try it yourself
- Add an offboarding job type with its own checker.
- Gate order_laptop behind approval when the model is 'developer'.

## What this lab covers
Automate a real multi-step job with an agent and make it trustworthy: planning, approvals, limits and an independent check that the job is finished.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. Other frameworks (keys needed)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
