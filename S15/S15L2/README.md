# Linear and Logistic Regression and Model Evaluation: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Train linear and logistic regression with scikit-learn and judge them like a professional: baselines, the right metrics, cross-validation, coefficients and a business threshold.

## What's inside
| Folder / file | What it is |
|---|---|
| `make_data.py` | Generates the two sample datasets (fixed seed) |
| `data/` | 600 sample tickets with resolution hours |
| `regression.py` | Linear regression vs a baseline: MAE, RMSE, R2, CV, coefficients, residual plot |
| `classification.py` | Logistic regression: confusion matrix, precision / recall / F1, ROC and PR AUC, thresholds, odds ratios |
| `test_models.py` | Tests: reproducible data, models beat baselines, threshold behavior |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- Python, the lecture "AI vs Machine Learning vs Deep Learning" (AI vs ML vs DL)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Run `python make_data.py` (the data/ files are already included; this shows how they were made).
2. Run `python regression.py` and read MAE, RMSE, R2 and the coefficients.
3. Open outputs/residuals.png.
4. Run `python classification.py` and read the confusion matrix, the report and the AUCs.
5. Pick a threshold from the table for a team that can call 40 customers.
6. Run `pytest -q`.

## Expected output
```
            model  MAE  RMSE    R2
  baseline (mean) 3.60  4.48 -0.00
linear regression 1.61  1.91  0.82
5-fold CV MAE: 1.61 +/- 0.05 hours
...
churn rate: 17.6% of 800 sample customers
baseline 'nobody churns': accuracy 0.825, recall 0.000  <- accuracy alone misleads
confusion matrix [[TN FP] [FN TP]]: [[158, 7], [26, 9]]
ROC AUC 0.813   PR AUC (average precision) 0.501
5-fold CV ROC AUC: 0.802 +/- 0.047
 threshold  precision  recall  flagged
       0.5      0.562   0.257       16
       0.4      0.500   0.400       28
       0.3      0.476   0.571       42
       0.2      0.407   0.686       59
```

## Troubleshooting
- ValueError: Found unknown categories -> Keep `OneHotEncoder(handle_unknown='ignore')` so a new category at prediction time does not fail
- ConvergenceWarning from LogisticRegression -> Scale the numeric features (StandardScaler, as here) or raise max_iter
- Slightly different numbers -> Another scikit-learn or numpy version can change the last digit; the conclusions stay the same

## Try it yourself
- Add `class_weight='balanced'` to the logistic regression and compare recall at 0.5.
- Replace LinearRegression with Ridge and compare CV MAE.
- Remove the category feature and see how much R2 drops.

## What this lab covers
Train linear and logistic regression with scikit-learn and judge them like a professional: baselines, the right metrics, cross-validation, coefficients and a business threshold.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Run

See `CHANGES.md` for what was corrected compared with the first version of these files.
