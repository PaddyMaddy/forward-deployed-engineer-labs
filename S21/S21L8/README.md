# A2A Agent Cards and Tasks Across Frameworks: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match A2A SDK, Google ADK, Microsoft Agent Framework as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Make agents from different frameworks work together through the A2A protocol: discovery with Agent Cards, tasks and their states, artifacts.

## What's inside
| Folder / file | What it is |
|---|---|
| `.env.example` | Placeholders for your own keys (copy to .env) |
| `a2a_client.py` | A2A client: card discovery, messages, multi-turn task, artifacts |
| `adk_procurement_agent.py` | Google ADK agent that delegates to the inventory agent (RemoteA2aAgent) and is exposed with to_a2a() |
| `inventory_agent.py` | A2A server (a2a-sdk 1.x): Agent Card, skills, executor with tasks incl. INPUT_REQUIRED and REJECTED |
| `maf_client.py` | Microsoft Agent Framework function tool (ask_inventory) calling the same agent |
| `requirements.txt` | Packages (minimum versions) |
| `test_a2a.py` | Tests: card discovery, task states, the MAF client |
| `data/` | Sample warehouse stock |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "The A2A Protocol and Choosing Your Agent Framework"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Start the inventory agent and read its Agent Card.
2. Run the a2a-sdk client.
3. Run the Microsoft Agent Framework client.
4. Optional: run the Google ADK agent.
5. Run `pytest -q`.

## Expected output
```
$ curl -s http://127.0.0.1:9999/.well-known/agent-card.json
{
    "name": "PaddyMaddy Inventory Agent",
    "description": "Checks and reserves IT equipment stock in the PaddyMaddy warehouse (sample data).",
    "supportedInterfaces": [
        {
            "url": "http://127.0.0.1:9999",
            "protocolBinding": "JSONRPC",
            "protocolVersion": "1.0"
        }
    ],
    "provider": {
        "url": "https://www.paddymaddy.com",
        "organization": "PaddyMaddy"
    },
    "version": "1.0.0",
    "capabilities": {
        "streaming": true
    },
    "defaultInputModes": [
        "text/plain"
$ python a2a_client.py
Agent Card: PaddyMaddy Inventory Agent v1.0.0 - Checks and reserves IT equipment stock in the PaddyMaddy warehouse (sample data).
  interface: JSONRPC http://127.0.0.1:9999  streaming=True
  skills: check_stock, reserve_stock

> How many LAP-STD-14 are available?
  task 83ff6718  state=TASK_STATE_COMPLETED  agent: Done.
  artifact: {"available": 9, "name": "Standard laptop 14-inch", "sku": "LAP-STD-14"}
  artifact: "9 x Standard laptop 14-inch available"
> Please reserve LAP-STD-14 for REQ-7781
  task 301182e3  state=TASK_STATE_INPUT_REQUIRED  agent: How many LAP-STD-14 should I reserve? 9 are free.
> 2
  task 301182e3  state=TASK_STATE_COMPLETED  agent: Reserved 2 x Standard laptop 14-inch.
  artifact: {"reserved_now": 2, "sku": "LAP-STD-14", "free_after": 7}
> Reserve 5 LAP-DEV-16 for REQ-7790
  task 4be03c5e  state=TASK_STATE_REJECTED  agent: Only 0 LAP-DEV-16 are free.
$ python maf_client.py
MAF tool ask_inventory -> TASK_STATE_COMPLETED: {"name": "27-inch monitor", "sku": "MON-27", "available": 35} | 35 x 27-inch monitor available
```

## Troubleshooting
- `ImportError: A2AStarletteApplication` -> a2a-sdk 1.x builds the app from routes (create_agent_card_routes + create_jsonrpc_routes); see the v0.3 -> v1.0 migration guide
- Numbers come back as 9.0 -> A2A data parts are protobuf Struct values (floats); convert them as tidy() does
- `maf_client.py` cannot connect -> Start `python inventory_agent.py` in the first terminal and keep it running

## Try it yourself
- Add a 'release_stock' skill.
- Turn on streaming in the client and print each status update.

## What this lab covers
Make agents from different frameworks work together through the A2A protocol: discovery with Agent Cards, tasks and their states, artifacts.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Server
2. Clients (second terminal)
3. Google ADK (key needed)
4. Test

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
