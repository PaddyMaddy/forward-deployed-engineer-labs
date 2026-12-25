# Deploying an AI App to Render, Railway, Replit and HF Spaces: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Hugging Face Spaces, Render as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Deploy one AI app to four platforms, learn what each one needs (port, health check, secrets, config file) and when a PaaS is enough.

## What's inside
| Folder / file | What it is |
|---|---|
| `api/, triage_core.py` | The service |
| `hf-space/` | Everything the Hugging Face Space needs |
| `render.yaml` | Render Blueprint |
| `.railway/railway.ts` | Railway Infrastructure as Code |
| `.replit` | Replit run and deployment |
| `tests/` | 5 tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Quick Operator Tools with Gradio and Streamlit" (Gradio)
- Free accounts on Hugging Face, Render, Railway and Replit (each has its own free plan limits)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements-dev.txt`.
4. Create free accounts on the platforms you want to try; push this folder to a GitHub repository of your own.

## Steps (same order as the video)
1. Run the API and the Gradio app locally.
2. Create the Space and push hf-space/.
3. Create the Render Blueprint.
4. Apply the Railway IaC file.
5. Import and deploy on Replit.
6. Compare cold starts, logs and secrets handling.

## Expected output
```
$ curl -s localhost:8000/health
{"status":"ok","platform":"local"}
$ curl -s -X POST localhost:8000/triage -H 'content-type: application/json' -d '{"text":"VPN drops on home wifi"}'
{"queue":"Network","priority":2,"reasons":["Network keywords: vpn, wifi"]}
Gradio (gradio_client): ('Hardware', 'P1 Critical', '- Hardware keywords: laptop, battery\n- urgent: swelling')
$ pytest -q
5 passed
```

## Troubleshooting
- Render: 'No open ports detected' -> Bind to 0.0.0.0 and $PORT (the startCommand does), not 127.0.0.1:8000
- First request after a while takes 30-60 s -> Free Render services spin down after 15 minutes idle; paid instances stay up
- Space build error: requirement not found -> Space requirements install on the Space's Python; pin gradio to the sdk_version in the README
- Railway warns that railway.json is deprecated -> Migrate with `railway config migrate --apply` and `railway config migrate cutover` (legacy files work until 2027-01-01)

## Try it yourself
- Add a Docker SDK Space that runs the FastAPI service (app_port 8000).
- Point a custom domain (triage.paddymaddy.com) at the Render service.
- Measure cold-start time on each platform with curl -w '%{time_total}'.

## What this lab covers
Deploy one AI app to four platforms, learn what each one needs (port, health check, secrets, config file) and when a PaaS is enough.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Local
2. Hugging Face Space
3. Render
4. Railway
5. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Creating a Hugging Face Space needs an account and a paid hardware choice
- Render dashboard Blueprint needs a real account, repository and token
- Railway login, link, plan and apply need a Railway account and project
- Replit import and Autoscale publishing need a Replit account (and paid plan)

See `CHANGES.md` for what was corrected compared with the first version of these files.
