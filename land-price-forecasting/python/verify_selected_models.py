"""Portfolio verification of the three selected land-index models.
New verification utility, not the original project script.
Run: python verify_selected_models.py
Uses the archived quarterly CSV rounded to six decimals.
"""
from pathlib import Path
import csv
import numpy as np

with (Path(__file__).parent / "quarterly_data.csv").open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 44 and rows[35]["Period"] == "2022Q4"
assert rows[-1]["Period"] == "2024Q4"

def design(t, lag):
    q = (t - 1) % 4 + 1
    return [1, t - 18.5, *(int(q == j) for j in (2, 3, 4)), lag]

expected = {"Residential": 2.541828, "Commercial": 1.744493, "Agricultural": 1.218033}
for sector, reference in expected.items():
    y = np.array([float(row[sector]) for row in rows])
    t = np.arange(1, 45)
    if sector == "Agricultural":
        x = np.column_stack((np.ones(44), np.log(t)))
        coef = np.linalg.lstsq(x[:36], y[:36], rcond=None)[0]
        forecast = x[36:] @ coef
    else:
        x = np.array([design(k, y[k-2]) for k in range(2, 37)])
        coef = np.linalg.lstsq(x, y[1:36], rcond=None)[0]
        forecast, lag = [], y[35]
        for k in range(37, 45):
            lag = float(np.dot(design(k, lag), coef))
            forecast.append(lag)
        forecast = np.array(forecast)
    error = y[36:] - forecast
    rmse = float(np.sqrt(np.mean(error**2)))
    print(f"{sector}: RMSE={rmse:.9f}, MAE={np.abs(error).mean():.6f}, MAPE={100*np.abs(error/y[36:]).mean():.6f}%")
    assert abs(rmse - reference) < 2e-6, (sector, rmse, reference)
