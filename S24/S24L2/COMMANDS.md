# Golden Datasets, Rubric Evals and a Calibrated LLM-as-Judge: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```bash
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

## 2. Run the evals and calibrate the judge

```bash
python evals/run_evals.py --version v1 --version v2
python evals/calibrate.py
pytest -q tests
```

## 3. Real LLM judge (optional)

```bash
cp .env.example .env   # then fill in your key
uv run --env-file .env python evals/run_evals.py --version v2 --judge openai
uv run --env-file .env python evals/calibrate.py --judge openai
```

## 4. promptfoo (optional, needs Node.js)

```bash
npx promptfoo@latest eval -c promptfooconfig.yaml
npx promptfoo@latest view
```
