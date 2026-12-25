# Agentic RAG with a Single Agent vs Multiple Agents: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match A2A SDK, Google ADK, Microsoft Agent Framework as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Decide between one RAG agent and several with numbers, not opinions.

## What's inside
| Folder / file | What it is |
|---|---|
| `.env.example` | Placeholders for your own keys (copy to .env) |
| `compare.py` | Runs 8 questions through both and compares accuracy, LLM calls, tokens, time |
| `embeddings.py` | Local hashing embedding model (offline stand-in for a real embedding model) |
| `fake_llm.py` | Offline stand-in chat model (RuleChatModel) and get_chat_model() to switch to a real one |
| `maf_version.py` | The same with Microsoft Agent Framework (agent.as_tool()) |
| `multi_agent.py` | Policy and product agents published over A2A; orchestrator routes and composes |
| `rag_rules.py` | Offline stand-in for the agents' model (tool choice, cited passages) |
| `requirements.txt` | Packages (minimum versions) |
| `retrieval.py` | Two in-memory indexes (policies, product sheets) |
| `single_agent.py` | Agentic RAG with one agent and two search tools |
| `test_agentic_rag.py` | Tests: routing, call counts, equal accuracy, Agent Cards |
| `data/` | 8 labeled questions |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Query Rewriting, Multi-Query, Reranking and Compression"
- The lecture "A2A Agent Cards and Tasks Across Frameworks"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Run `python compare.py`.
2. Read the per-question rows and the totals.
3. Optional: run the Microsoft Agent Framework version.
4. Run `pytest -q`.

## Expected output
```
question                                                           single      multi
How many days of annual leave do employees get?                     OK 2c      OK 4c
What is the meal limit per day abroad?                              OK 2c      OK 4c
How fast must a P1 incident be resolved?                            OK 2c      OK 4c
How long are passwords at minimum?                                  OK 2c      OK 4c
What does Ticket Copilot cost per seat?                             OK 2c      OK 4c
Which ERPs does Invoice Matcher connect to?                       MISS 2c    MISS 4c
Which port does the PaddyMaddy Connect TLS fallback use?            OK 2c      OK 4c
Can a contractor use PaddyMaddy Connect, and for how long is        OK 2c      OK 6c
(c = LLM calls for that question)
single agent       correct 7/8  LLM calls  16  tokens  2068  wall time 63 ms (offline model)
multi-agent (A2A)  correct 7/8  LLM calls  34  tokens  4184  wall time 127 ms (offline model)

Cross-domain answer (multi-agent): PaddyMaddy Connect is the company VPN client for Windows, macOS, iOS and Android. [paddymaddy-connect#0] It supports employees and contractors; contractor access needs a sponsor and follows the remote access policy. [paddymaddy-connect#1] It cites the knowledge article it used and never closes tickets on its own; an agent must approve. [ticket-copilot#1] PaddyMaddy staff connect to internal systems from home or a client site through the PaddyMaddy Connect VPN client. [vpn-access#0] Remote access for contractors is approved by their sponsor and expires after 90 days. [vpn-access#5] Switch the client to the TLS fallback profile (Settings > Profile > PaddyMaddy-TLS) and connect again. [vpn-access#3]
```

## Troubleshooting
- Wall times differ from the sample -> Expected: they depend on your machine; compare the ratio
- Both miss the ERP question -> A retrieval miss ('ERPs' vs 'ERP'): fix retrieval (see the lecture "Query Rewriting, Multi-Query, Reranking and Compression"), not the agent design

## Try it yourself
- Add a third domain (HR handbook) and see where multi-agent starts to pay off.
- Run the two specialists as real A2A servers on two ports (set POLICY_AGENT_URL / PRODUCT_AGENT_URL).

## What this lab covers
Decide between one RAG agent and several with numbers, not opinions.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. Microsoft Agent Framework (key needed)
3. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
