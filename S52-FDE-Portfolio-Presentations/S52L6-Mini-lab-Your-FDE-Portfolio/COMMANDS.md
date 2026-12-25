# Your FDE Portfolio and Recorded Mock Rounds: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Check

```bash
python tools/check_submission.py templates
python tools/check_submission.py sample-submission
mkdir -p sample-submission/portfolio/tools
cp tools/build_portfolio.py sample-submission/portfolio/tools/
cd sample-submission/portfolio; python tools/build_portfolio.py; cd ../..
python tools/score_rounds.py sample-submission/rounds/scorecards.yaml
cp -r templates my-submission
python tools/check_submission.py my-submission
python tools/score_rounds.py my-submission/rounds/scorecards.yaml
pytest -q
```
