"""Reference implementation reconstructed from Appendix G of the project report.
Not the original 314-line script. No claim of exact reproduction without source data.
"""
import argparse
from pathlib import Path
import json
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import make_pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

NUMERIC = ["Year", "Lag_1", "Lag_2", "Lag_4", "Rolling_Mean_4"]
CATEGORICAL = ["Region", "Quarter"]
PREDICTORS = CATEGORICAL + NUMERIC
TARGET = "Transaction_Count"

def load_panel(path):
    p = pd.read_csv(path)
    p = p[["Region", "Period", TARGET]].copy()
    if p.isna().any().any():
        raise ValueError("Missing data; supply a complete regional panel.")
    p["Period"] = pd.PeriodIndex(p["Period"], freq="Q")
    p[TARGET] = pd.to_numeric(p[TARGET], errors="raise")
    if not np.isfinite(p[TARGET]).all() or (p[TARGET] < 0).any():
        raise ValueError("Counts must be finite and nonnegative.")
    periods = pd.period_range("2020Q1", "2026Q1", freq="Q")
    if p.Region.nunique() != 13 or p.duplicated(["Region", "Period"]).any():
        raise ValueError("Expected 13 regions and unique region-quarter keys.")
    for _, g in p.groupby("Region"):
        if set(g.Period) != set(periods):
            raise ValueError("Expected every quarter from 2020Q1 to 2026Q1.")
    return p

def features(panel):
    x = panel.sort_values(["Region", "Period"]).copy()
    g = x.groupby("Region")[TARGET]
    for lag in (1, 2, 4):
        x[f"Lag_{lag}"] = g.shift(lag)
    x["Rolling_Mean_4"] = g.transform(lambda s: s.shift(1).rolling(4).mean())
    x["Year"], x["Quarter"] = x.Period.dt.year, x.Period.dt.quarter
    return x.dropna(subset=NUMERIC).copy()

def metrics(y, p):
    y, p = np.asarray(y, float), np.asarray(p, float)
    denominator = np.abs(y).sum()
    return {"MAE": float(mean_absolute_error(y,p)),
            "RMSE": float(np.sqrt(mean_squared_error(y,p))),
            "WAPE_Percent": float(100*np.abs(y-p).sum()/denominator) if denominator else float("nan"),
            "R2": float(r2_score(y,p))}

def build(params):
    transform = ColumnTransformer([
        ("category", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL),
        ("numeric", "passthrough", NUMERIC)])
    return make_pipeline(transform, RandomForestRegressor(
        n_estimators=200, random_state=521, n_jobs=1, **params))

def forecast(train, future, params):
    model = build(params)
    model.fit(train[PREDICTORS], train[TARGET])
    return np.maximum(0, model.predict(future[PREDICTORS]))

def run(path, out):
    data = features(load_panel(path))
    dev = data[data.Period <= pd.Period("2024Q4")]
    test = data[data.Period > pd.Period("2024Q4")]
    assert (len(data), len(dev), len(test)) == (273, 208, 65)
    validation_periods = pd.period_range("2024Q1", "2024Q4", freq="Q")
    grid = [{"max_depth": d, "min_samples_leaf": l} for d in (3,5,None) for l in (2,5)]
    candidates = []
    for params in grid:
        parts = []
        for q in validation_periods:
            train = dev[dev.Period < q]
            future = dev[dev.Period == q].copy()
            future["Random_Forest"] = forecast(train, future, params)
            parts.append(future)
        pred = pd.concat(parts)
        score = metrics(pred[TARGET], pred.Random_Forest)["WAPE_Percent"]
        candidates.append((score, params, pred))
    _, best, val = min(candidates, key=lambda item: item[0])
    test = test.copy()
    test["Random_Forest"] = forecast(dev, test, best)
    results = []
    for window, frame in (("Validation", val), ("Retrospective_Holdout", test)):
        for method, col in (("Random Forest", "Random_Forest"), ("Seasonal Naive", "Lag_4")):
            results.append({"Window":window, "Model":method, **metrics(frame[TARGET], frame[col])})
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(results).to_csv(out/"scores.csv", index=False)
    test[["Region","Period",TARGET,"Lag_4","Random_Forest"]].to_csv(out/"holdout.csv", index=False)
    pd.DataFrame([{"Parameters":json.dumps(params),"Validation_WAPE_Percent":score}
                  for score, params, _ in candidates]).to_csv(out/"tuning.csv", index=False)
    print("Selected:", best)
    print(pd.DataFrame(results).to_string(index=False))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel")
    parser.add_argument("--out", default="results")
    args = parser.parse_args()
    run(args.panel, args.out)
