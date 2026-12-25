# Quick Operator Tools with Gradio and Streamlit: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Turn Python logic into tools your operations team can use today, without a front-end project, and keep them testable.

## What's inside
| Folder / file | What it is |
|---|---|
| `triage.py` | The logic both tools share |
| `gradio_app.py` | Triage desk (Gradio) |
| `streamlit_app.py` | Queue dashboard (Streamlit) |
| `data/` | Sample tickets |
| `tests/` | 7 tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- Python basics and pandas
- No API keys: the triage is rule-based on purpose

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read triage.py.
2. Run the Gradio app and try the examples.
3. Call it from Python with gradio_client.
4. Run the Streamlit dashboard and use the filters and the editor.
5. Run `pytest -q`.

## Expected output
```
Gradio:
  'My laptop battery is swelling and the case is bending' -> Hardware | P1 Critical | matched Hardware keywords: laptop, battery; urgent words: swelling | Confidence: 95%
  'VPN keeps dropping every few minutes on home wifi'     -> Network | P2 High | Confidence: 80%
  'MFA prompt loops on my phone and I cannot sign in'     -> Access | P2 High
  'When is the next town hall?'                           -> Inquiry | P4 Low | Confidence: 40%
Streamlit (defaults): Tickets 10 | Critical (P1) 2 | Unassigned 7 | Older than 24 h 1
$ pytest -q
7 passed
```

## Troubleshooting
- TypeError: Blocks.__init__() got an unexpected keyword argument 'theme' -> Gradio 6 moved theme, css and js to launch(): demo.launch(theme=...)
- Port 7860 / 8501 already in use -> Stop the other app or pass server_port= (Gradio) / --server.port (Streamlit)
- Streamlit reruns the whole script on every click -> That is how Streamlit works: cache data with @st.cache_data and keep state in st.session_state
- Assignee cells show 'None' -> That is the editor's placeholder for an empty value; the data holds an empty string

## Try it yourself
- Replace classify() with an LLM call and show the model's reasoning as the reasons.
- Make Save call the tickets API from the lecture "Next.js Components, Routing, Forms, Tables and API Calls" (PATCH /api/tickets/{number}).
- Expose the Gradio app as an MCP server with launch(mcp_server=True).

## What this lab covers
Turn Python logic into tools your operations team can use today, without a front-end project, and keep them testable.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Gradio
3. Streamlit
4. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
