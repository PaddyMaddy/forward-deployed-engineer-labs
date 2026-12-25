# Cost Monitoring, Model Routing and Graceful Degradation: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Python, LiteLLM-style router as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Build the reliability layer every production AI service needs: cost tracking, model routing with fallbacks, a circuit breaker and graceful degradation.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/` | Pipeline, stand-in models and the router |
| `kb/, prompts/` | Knowledge base and prompt |
| `simulate_day.py` | Replays a day of traffic with an outage |
| `config/` | Prices, budget, and the LiteLLM proxy equivalent |
| `tests/` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Structured Logs and OpenTelemetry GenAI Traces into Grafana"
- The lecture "Storing LLM Keys Safely and Capping API Spend" (spend limits)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the prices and the router.
2. Run the simulation and read the route line and events.
3. Try a longer outage and a bigger budget.
4. Optional: run the LiteLLM proxy with the same policy.

## Expected output
```
1:P 2:P 3:P 4:P 5:P 6:P 7:P 8:F 9:F 10:F 11:F 12:F 13:F 14:F 15:F 16:F 17:F 18:F 19:P 20:P 21:S 22:S 23:S 24:S 25:S 26:S 27:C 28:C 29:C 30:C
routes: {'primary': 9, 'fallback': 11, 'small': 6, 'cache': 4}
event: breaker OPEN for primary after 500
event: breaker CLOSED for primary
event: breaker OPEN for small after 500
spent $0.00840 of $0.01000 | by model primary $0.00348, fallback $0.00492, small $0.00000
primary provider was called 14 times (the open breaker skipped it during the outage)
```

## Good to know
- The router caches every successful answer, also one from the small model. "Try it yourself" shows how to limit that.
- The safe message says the question was saved. This lab only returns the text; a real service must store the question first.

## Troubleshooting
- Every request goes to the small model -> The budget's soft limit is reached: raise daily_usd in config/prices.yaml
- pip installs litellm 1.82.7 or 1.82.8 -> Never: pin >=1.83.0 and use a lock file with hashes

## Try it yourself
- Add a per-request max cost and refuse long prompts above it.
- Cache only answers from primary or fallback, never from a degraded route.
- Add jitter to the retry backoff.

## What this lab covers
Build the reliability layer every production AI service needs: cost tracking, model routing with fallbacks, a circuit breaker and graceful degradation.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Run
3. LiteLLM proxy (needs provider keys)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- SIM, the LiteLLM proxy call needs paid provider keys
- SIM, the fallback proof needs real OpenAI and Anthropic keys

See `CHANGES.md` for what was corrected compared with the first version of these files.
