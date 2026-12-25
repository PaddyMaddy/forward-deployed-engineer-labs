# An AI Assistant for Card-Operations Staff and the Handover Pack: Commands

Every command shown in the video, in order. Run them inside the `final/` folder of these exercise files (`cd final`).
The video runs them in bash (Ubuntu in WSL on Windows); they work the same in PowerShell, macOS or Linux.

## 0. Setup (once)

```bash
cd final
python3 -m venv .venv && source .venv/bin/activate      # Windows PowerShell: python -m venv .venv; .venv\Scripts\activate
pip install -r requirements.txt
python tools/get_carddemo.py                            # optional: needed for the full pytest count (section 3)
cobc --version                                          # optional: GnuCOBOL 3.2, needed for the full pytest count
```

## 1. Ask the assistant

```bash
python -m assistant.graph "Why was account 105 charged interest this month?"
python -m assistant.graph "Why is the interest on account 104 zero?"
python -m assistant.graph "What is the balance and limit of account 103?"
python -m assistant.graph "Is interest rounded or truncated?"
python -m assistant.graph "Please refund the interest on account 101"
```

## 2. Against a running service (optional; not shown in the video)

```bash
uvicorn service.api:app --port 9961
# in a second terminal:
CARDOPS_API=http://127.0.0.1:9961 python -m assistant.graph "Explain the interest on account 101"
```

## 3. Evals and tests

```bash
python -m assistant.evals      # 9/9 passed
pytest -q                      # with vendor/carddemo and GnuCOBOL: 22 passed; without both: 20 passed, 2 skipped
```
