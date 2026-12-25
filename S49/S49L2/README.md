# An A2A Hand-Off to an Agent on Another Framework: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match LangGraph, MCP SDK, A2A SDK, Google ADK or Microsoft Agent Framework, ServiceNow PDI as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Connect agents built on different frameworks with the A2A protocol: publish an agent card, serve a Microsoft Agent Framework agent, and call it from a LangGraph team.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project from the lecture "A Supervisor Agent Team with ServiceNow via MCP and Runbook RAG". Work here. |
| `final/change_agent/` | The change agent (Agent Framework) and its A2A server |
| `final/agents/a2a_client.py` | A2A client with an allowlist |
| `final/agents/change_node.py` | The hand-off worker |
| `final/tests/` | 9 tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "A Supervisor Agent Team with ServiceNow via MCP and Runbook RAG" (starts from its final/)
- Agent interoperability: A2A

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Build the change agent and its server.
2. Start the mock and the change agent; read the agent card.
3. Build the A2A client and the change worker.
4. Run the VPN incident and check the change request in the mock (or your PDI).
5. Run the tests.

## Expected output
```
change (A2A -> paddymaddy-change-manager): TASK_STATE_COMPLETED: Created CHG0030001 for vpn-gw-02: New (awaiting approval), window Sun 02:00-04:00 CT, risk low.
supervisor -> FINISH
```

## Troubleshooting
- 'Message must be from a user' -> Create the outgoing message with role=Role.ROLE_USER (new_text_message defaults to the agent role)
- Agent card warning 'protocol_version missing' -> Set protocol_version='1.0' on each AgentInterface
- The calling agent gets an empty reply -> The executor must publish the answer (artifact 'change-request') before complete(); check a2a_executor.py

## Try it yourself
- Rebuild the change agent with Google ADK and expose it with ADK's A2A support; the LangGraph side does not change.
- Add streaming (capabilities.streaming=True) and print status updates.

## What this lab covers
Connect agents built on different frameworks with the A2A protocol: publish an agent card, serve a Microsoft Agent Framework agent, and call it from a LangGraph team.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Three terminals (each in the project folder, with the venv active)
3. Tests
4. Optional: one terminal, nothing else to start

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
