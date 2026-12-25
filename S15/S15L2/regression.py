"""Linear regression: predict hours to resolve a ticket, and judge the model honestly against a baseline."""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

HERE = Path(__file__).parent
NUMERIC = ["priority", "comments", "reopened", "text_length"]
CATEGORICAL = ["category"]


def load() -> tuple[pd.DataFrame, pd.Series]:
    df = pd.read_csv(HERE / "data" / "ticket_effort.csv")
    return df[NUMERIC + CATEGORICAL], df["resolution_hours"]


def model():
    prep = ColumnTransformer([("num", StandardScaler(), NUMERIC), ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL)])
    return make_pipeline(prep, LinearRegression())


def evaluate(name, est, x_tr, x_te, y_tr, y_te) -> dict:
    pred = est.fit(x_tr, y_tr).predict(x_te)
    return {"model": name, "MAE": mean_absolute_error(y_te, pred), "RMSE": root_mean_squared_error(y_te, pred), "R2": r2_score(y_te, pred)}


def main() -> dict:
    x, y = load()
    x_tr, x_te, y_tr, y_te = train_test_split(x, y, test_size=0.2, random_state=42)
    rows = [evaluate("baseline (mean)", DummyRegressor(), x_tr, x_te, y_tr, y_te),
            evaluate("linear regression", lin := model(), x_tr, x_te, y_tr, y_te)]
    print(pd.DataFrame(rows).round(2).to_string(index=False))
    cv = cross_val_score(model(), x, y, cv=KFold(5, shuffle=True, random_state=42), scoring="neg_mean_absolute_error")
    print(f"5-fold CV MAE: {-cv.mean():.2f} +/- {cv.std():.2f} hours")
    names = lin[0].get_feature_names_out()
    coefs = pd.Series(lin[-1].coef_, index=[n.split("__")[1] for n in names]).sort_values()
    print("Coefficients (hours; numeric features per 1 standard deviation):")
    print(coefs.round(2).to_string())
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        pred = lin.predict(x_te)
        (HERE / "outputs").mkdir(exist_ok=True)
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.scatter(pred, y_te - pred, s=12)
        ax.axhline(0, color="grey")
        ax.set(xlabel="predicted hours", ylabel="residual (actual - predicted)", title="Residuals: no pattern = linear model fits")
        fig.tight_layout()
        fig.savefig(HERE / "outputs" / "residuals.png", dpi=120)
        print("saved outputs/residuals.png")
    except ImportError:
        pass
    return {r["model"]: r for r in rows} | {"cv_mae": -cv.mean()}


if __name__ == "__main__":
    main()
