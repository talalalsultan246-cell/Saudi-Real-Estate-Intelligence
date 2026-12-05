# %% [markdown]
# # MIS521 Saudi Real Estate Analysis in Jupyter
# ## Group 2 · Phase 3 · Reproducible analysis
# This notebook reads the supplied transaction data, checks data quality, calculates KPIs and runs a historical forecast evaluation. It also analyses the linked KAPSARC index file and creates three index charts.
# 
# **Decision question:** How can regional and time-based market indicators support monitoring and informed real estate decisions?
# 
# **Scope:** Power Query prepared the dashboard data. Python independently validates the supplied file and performs the analyses below. The transaction median is measured in SAR/m²; the separate price indices use 2014 = 100. This notebook does not estimate an individual property's investment return.
# 
# **Run instructions:** Install `pandas numpy matplotlib nbformat nbclient ipykernel`, set the transaction file path in Step 1, then choose **Kernel → Restart Kernel and Run All Cells**. Keep this notebook in the `Jupyter` folder of the extracted package. The original transaction CSV is supplied separately. All outputs are saved in `Outputs`.

# %% [markdown]
# ## 1. Environment and source paths
# Set the CSV path once. Each later cell uses the same source. The execution timestamp and file fingerprints support reproducibility.

# %%
from pathlib import Path
from datetime import datetime, timezone
import os, sys, json, hashlib, platform
import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from IPython.display import display, Image

NOTEBOOK_DIR = Path.cwd()
PACKAGE_DIR = NOTEBOOK_DIR.parent
# On your computer, replace this filename with the location of your transaction CSV.
TRANSACTION_CSV = Path(
    os.environ.get("MIS521_TRANSACTIONS", "../Saudi_Real_Estate_Phase2_Final.csv")
)
INDEX_CSV = PACKAGE_DIR / "KAPSARC" / "KAPSARC-RE-Price-Index-2014base.csv"
OUTPUT_DIR = NOTEBOOK_DIR / "Outputs"
OUTPUT_DIR.mkdir(exist_ok=True)
started_utc = datetime.now(timezone.utc).isoformat()
assert (
    TRANSACTION_CSV.is_file()
), "Set TRANSACTION_CSV to the supplied transaction file."
assert INDEX_CSV.is_file(), "Keep the KAPSARC source folder beside the Jupyter folder."
print("Started (UTC):", started_utc)
print("Python:", platform.python_version())
print("pandas:", pd.__version__, "NumPy:", np.__version__)
print("Transaction source:", TRANSACTION_CSV.name)
print("Index source:", INDEX_CSV.name)
src = TRANSACTION_CSV
out = OUTPUT_DIR / "Transactions"
out.mkdir(exist_ok=True)


# %% [markdown]
# ## 2. Read transactions and validate numeric and date fields
# Parse dates and numbers, check unique references and valid prices, and calculate price per square metre only when area is positive. The checks stop execution if invalid dates, references or prices are found. Records with invalid area remain in transaction counts and values.

# %%
cols = [
    "الرقم المرجعي للصفقة",
    "تاريخ الصفقة ميلادي",
    "المنطقة",
    "المدينة",
    "تصنيف العقار",
    "السعر",
    "المساحة",
]
d = pd.read_csv(src, usecols=cols, dtype={"الرقم المرجعي للصفقة": "string"})
d["date"] = pd.to_datetime(d["تاريخ الصفقة ميلادي"], errors="coerce")
d["year"] = d.date.dt.year
d["quarter"] = d.date.dt.to_period("Q")
d["price"] = pd.to_numeric(d["السعر"], errors="coerce")
d["area"] = pd.to_numeric(d["المساحة"], errors="coerce")
d["rate"] = d.price / d.area.where(d.area > 0)
assert d.date.notna().all(), "Invalid date requires review"
assert d["الرقم المرجعي للصفقة"].nunique() == len(
    d
), "Duplicate or missing references require review"
assert np.isfinite(d.price).all(), "Missing/infinite prices require review"
assert (d.price >= 0).all(), "Negative price requires review"
quality = pd.DataFrame(
    {
        "Check": [
            "Rows",
            "Unique references",
            "Invalid/nonpositive area",
            "First date",
            "Last date",
        ],
        "Result": [
            len(d),
            d["الرقم المرجعي للصفقة"].nunique(),
            int((~(d.area > 0)).sum()),
            str(d.date.min().date()),
            str(d.date.max().date()),
        ],
    }
)
display(quality)
print("Date, reference and price assertions: PASSED")


# %% [markdown]
# ## 3. Standardise region and property classification labels
# Map the observed Arabic labels to the canonical labels used for comparisons. Unmapped labels trigger an error. This independently reproduces the label mapping for analysis; it does not replace the Power Query transformation history.

# %%
regions = {
    "منطقة الشرقية": "Eastern Province",
    "المنطقة الشرقية": "Eastern Province",
    "منطقة الرياض": "Riyadh",
    "منطقة مكة المكرمه": "Makkah",
    "منطقة مكة المكرمة": "Makkah",
    "منطقة عسير": "Asir",
    "منطقة القصيم": "Qassim",
    "منطقة الباحة": "Al Bahah",
    "منطقة المدينة المنوره": "Madinah",
    "منطقة المدينة المنورة": "Madinah",
    "منطقة نجران": "Najran",
    "منطقة جازان": "Jazan",
    "منطقة الحدود الشمالية": "Northern Borders",
    "منطقة تبوك": "Tabuk",
    "منطقة حائل": "Hail",
    "منطقة الجوف": "Al Jouf",
}
d["region"] = d["المنطقة"].str.strip().map(regions)
assert d.region.notna().all()
classes = {
    "سكني": "Residential",
    "تجاري": "Commercial",
    "زراعي": "Agricultural",
    "صناعي": "Industrial",
    "سكني تجاري": "Residential/commercial",
    "أخرى": "Other",
}
d["class"] = d["تصنيف العقار"].str.strip().map(classes)
assert d["class"].notna().all()
print("Original region labels:", d["المنطقة"].nunique())
print("Canonical regions:", d.region.nunique())
display(
    d[["المنطقة", "region"]]
    .drop_duplicates()
    .sort_values("region")
    .reset_index(drop=True)
)


# %% [markdown]
# ## 4. Annual, regional and classification KPIs
# Count transaction rows, sum recorded value, calculate the median valid price per m² and calculate average transaction value. Compare complete years 2024 and 2025. The 2026 row contains Q1 only and should not be compared as a full year.

# %%
annual = d.groupby("year").agg(
    count=("price", "size"), value=("price", "sum"), median=("rate", "median")
)
annual["average"] = annual.value / annual["count"]
annual.to_csv(out / "annual_kpis.csv")
regional = (
    d[d.year.isin([2024, 2025])]
    .groupby(["region", "year"])
    .agg(count=("price", "size"), value=("price", "sum"), median=("rate", "median"))
)
regional.to_csv(out / "regional_comparison.csv")
seg = (
    d[d.year.isin([2024, 2025])]
    .groupby(["class", "year"])
    .agg(count=("price", "size"), value=("price", "sum"), median=("rate", "median"))
)
seg.to_csv(out / "class_comparison.csv")
display(annual.round(2))
display(regional.loc[["Riyadh", "Makkah", "Eastern Province", "Asir"]].round(2))


# %% [markdown]
# ## 5. Quarterly target and historical forecasts
# The target is the quarterly median transaction price per m². SMA3 uses the mean of the preceding three quarters. The naïve benchmark uses the preceding quarter. Shifting the observed series by one quarter prevents the target quarter from entering its own forecast. Evaluation is one quarter ahead, rolled forward through nine observed quarters, not a fixed nine-quarter forecast.

# %%
q = (
    d.groupby("quarter")
    .agg(
        actual=("rate", "median"),
        count=("price", "size"),
        value=("price", "sum"),
        valid_rates=("rate", "count"),
    )
    .sort_index()
)
assert q.index.equals(pd.period_range(q.index.min(), q.index.max(), freq="Q"))
q["SMA3"] = q.actual.shift(1).rolling(3).mean()
q["Naive"] = q.actual.shift(1)
test = q.loc["2024Q1":"2026Q1"].copy()
for m in ["SMA3", "Naive"]:
    test[m + "_AE"] = (test.actual - test[m]).abs()
    test[m + "_APE"] = 100 * test[m + "_AE"] / test.actual
display(test[["actual", "SMA3", "Naive", "SMA3_AE", "SMA3_APE"]].round(2))


# %% [markdown]
# ## 6. Audit information cutoffs
# Recalculate each SMA3 forecast as an explicit mean of three earlier quarters and check it against the vectorised result. Passing these checks verifies calculation and timing, not predictive certainty.

# %%
# Audit every forecast against an explicit mean of earlier observations.
audit = []
for target, row in test.iterrows():
    lags = [target - i for i in [3, 2, 1]]
    assert all(t < target for t in lags)
    manual = float(q.loc[lags, "actual"].mean())
    assert np.isclose(manual, row.SMA3, rtol=1e-12, atol=1e-10)
    assert np.isclose(float(q.loc[target - 1, "actual"]), row.Naive)
    audit.append(
        {
            "target_quarter": str(target),
            "information_cutoff": str(target - 1),
            "lag_3_quarter": str(lags[0]),
            "lag_3_actual": float(q.loc[lags[0], "actual"]),
            "lag_2_quarter": str(lags[1]),
            "lag_2_actual": float(q.loc[lags[1], "actual"]),
            "lag_1_quarter": str(lags[2]),
            "lag_1_actual": float(q.loc[lags[2], "actual"]),
            "SMA3_forecast": manual,
            "actual": float(row.actual),
            "absolute_error": float(row.SMA3_AE),
            "absolute_percentage_error": float(row.SMA3_APE),
            "earlier_quarters_only": True,
        }
    )
pd.DataFrame(audit).to_csv(out / "forecast_validation_audit.csv", index=False)
display(
    pd.DataFrame(audit)[
        [
            "target_quarter",
            "information_cutoff",
            "SMA3_forecast",
            "actual",
            "earlier_quarters_only",
        ]
    ].round(2)
)
print("Earlier-quarter calculation checks passed:", len(audit), "/", len(test))


# %% [markdown]
# ## 7. Forecast accuracy and sensitivity
# MAE is measured in SAR/m²; MAPE is the mean absolute percentage error. A source-sensitivity calculation excludes Q2 2025 and every forecast that uses it among its three lags. This is a sensitivity exercise, not proof that the supplied quarter is missing or invalid.

# %%
# Common test origins: exclude the disputed target and all forecasts using it as a lag.
bad = pd.Period("2025Q2", freq="Q")
safe = test.loc[
    [t != bad and all(t - i != bad for i in range(1, 4)) for t in test.index]
]
metrics = {
    m: {
        "MAE": float(test[m + "_AE"].mean()),
        "MAPE": float((test[m + "_AE"] / test.actual).mean() * 100),
        "MAE_sensitivity": float(safe[m + "_AE"].mean()),
    }
    for m in ["SMA3", "Naive"]
}
summary = {
    "rows": len(d),
    "input_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
    "first_date": str(d.date.min().date()),
    "last_date": str(d.date.max().date()),
    "quarters": len(q),
    "invalid_area": int((~(d.area > 0)).sum()),
    "evaluation_quarters": len(test),
    "sensitivity_quarters": len(safe),
    "forecast_scope": "historical one-quarter-ahead validation",
    "earlier_quarters_only_checks_passed": len(audit),
    "metrics": metrics,
}
(out / "analysis_summary.json").write_text(json.dumps(summary, indent=2))
q.to_csv(out / "quarterly_series.csv")
test.to_csv(out / "forecast_backtest.csv")
safe.to_csv(out / "forecast_sensitivity.csv")
display(pd.DataFrame(metrics).T.round(3))
transaction_summary = summary.copy()
print("Historical evaluation quarters:", len(test))
print("Sensitivity evaluation quarters:", len(safe))


# %% [markdown]
# ## 8. Transaction and forecast figures
# These figures are regenerated from the calculated tables. They show measured differences and historical forecast errors; they do not establish causes for price changes.

# %%
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titleweight": "bold",
    }
)
purple = "#8127EB"
teal = "#19ADC2"
orange = "#F58B1F"
f, axs = plt.subplots(1, 3, figsize=(10.5, 2.5))
for ax, key, label, scale in zip(
    axs,
    ["count", "value", "median"],
    [
        "Transactions (thousands)",
        "Recorded value (SAR billion)",
        "Median price (SAR per m²)",
    ],
    [1000, 1e9, 1],
):
    vals = annual.loc[[2024, 2025], key] / scale
    bars = ax.bar(["2024", "2025"], vals, color=[teal, purple], width=0.55)
    ax.set_title(label, fontsize=10)
    ax.set_ylim(0, vals.max() * 1.25)
    for b, v in zip(bars, vals):
        ax.text(
            b.get_x() + b.get_width() / 2,
            v + vals.max() * 0.035,
            f"{v:,.1f}",
            ha="center",
            fontsize=10,
        )
f.tight_layout()
f.savefig(out / "figure1_kpis.png", dpi=220)
plt.close(f)
f, axs = plt.subplots(1, 2, figsize=(10.5, 2.8))
rr = regional["count"].unstack()
order = rr[2025].nlargest(6).index
x = np.arange(len(order))
axs[0].barh(x - 0.18, rr.loc[order, 2024] / 1000, height=0.35, color=teal, label="2024")
axs[0].barh(
    x + 0.18, rr.loc[order, 2025] / 1000, height=0.35, color=purple, label="2025"
)
axs[0].set_yticks(x, order)
axs[0].invert_yaxis()
axs[0].set_xlabel("Transactions (thousands)")
axs[0].legend(frameon=False, fontsize=8)
a = seg["count"].unstack()
order2 = ["Residential", "Commercial", "Agricultural"]
x = np.arange(3)
axs[1].bar(x - 0.18, a.loc[order2, 2024] / 1000, width=0.35, color=teal, label="2024")
axs[1].bar(x + 0.18, a.loc[order2, 2025] / 1000, width=0.35, color=purple, label="2025")
axs[1].set_xticks(x, order2, fontsize=9)
axs[1].set_ylabel("Transactions (thousands)")
axs[1].legend(frameon=False, fontsize=8)
f.tight_layout()
f.savefig(out / "figure2_segments.png", dpi=220)
plt.close(f)
f, ax = plt.subplots(figsize=(10.5, 2.9))
t = test.index.astype(str)
ax.plot(t, test.actual, "o-", color=purple, label="Observed median")
ax.plot(t, test.SMA3, "s--", color=teal, label="SMA3 one step forecast")
ax.plot(t, test.Naive, ":", color=orange, label="Previous quarter benchmark")
ax.set_ylabel("SAR per m²")
ax.tick_params(axis="x", rotation=30)
ax.legend(frameon=False, ncol=3, fontsize=8)
ax.grid(axis="y", alpha=0.2)
f.tight_layout()
f.savefig(out / "figure3_backtest.png", dpi=220)
plt.close(f)

for name in ["figure1_kpis.png", "figure2_segments.png", "figure3_backtest.png"]:
    display(Image(filename=str(out / name), width=1000))


# %% [markdown]
# ## 9. Residential city comparison
# Compare residential transactions in Riyadh city, Jeddah and Dammam for 2024 and 2025. Residential classification includes the source records in that category and is not a villa-only filter.

# %%
# Residential city comparison extends the user decision question using measured data.
city_ar = {"الرياض": "Riyadh city", "جده": "Jeddah", "الدمام": "Dammam"}
city = d[
    (d["class"] == "Residential")
    & d.year.isin([2024, 2025])
    & d["المدينة"].isin(city_ar)
].copy()
city["city_en"] = city["المدينة"].map(city_ar)
city = city.groupby(["city_en", "year"]).agg(
    transactions=("price", "size"),
    median_sar_m2=("rate", "median"),
    value_sar=("price", "sum"),
)
city.to_csv(out / "residential_city_comparison.csv")
f, ax = plt.subplots(figsize=(10.5, 2.5))
cc = city["median_sar_m2"].unstack().loc[["Riyadh city", "Jeddah", "Dammam"]]
x = np.arange(3)
for year, offset, color in [(2024, -0.18, teal), (2025, 0.18, purple)]:
    bars = ax.bar(x + offset, cc[year], width=0.35, color=color, label=str(year))
    for bar, v in zip(bars, cc[year]):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            v + 35,
            f"{v:,.0f}",
            ha="center",
            fontsize=9,
        )
ax.set_xticks(x, cc.index)
ax.set_ylabel("Residential median (SAR per m²)")
ax.set_ylim(0, 3500)
ax.legend(frameon=False, ncol=2)
ax.grid(axis="y", alpha=0.12)
f.tight_layout()
f.savefig(out / "figure4_residential_cities.png", dpi=220)
plt.close(f)
display(city.round(2))
display(Image(filename=str(out / "figure4_residential_cities.png"), width=1000))


# %% [markdown]
# ## 10. Read and validate the separate KAPSARC index file
# Use the exact GitHub CSV recorded in the source manifest. Check its byte identity, fields, missing values and duplicate keys. Select quarterly observations, retaining the original indicator labels. The selected series cover Q1 2014 to Q4 2024, with 44 quarters per series.
# 
# [Linked source](https://github.com/civillizard/Saudi-Real-Estate-Data/blob/aaa15d33ae831fab9a0fc007bc6112c13eeae3af/kapsarc/KAPSARC-RE-Price-Index-2014base.csv) · Unit: **index points, 2014 = 100**.

# %%
src = INDEX_CSV
out = OUTPUT_DIR / "Indices"
out.mkdir(exist_ok=True)
raw = src.read_bytes()
source_blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
assert (
    source_blob == "3d82308ac4109e0b5283a2e150fee7e910e2a868"
), "Source version differs; review before updating report"
d = pd.read_csv(src, sep=";", encoding="utf-8-sig")
assert list(d.columns) == ["periodicity", "year", "quarter", "indicator", "value"]
assert not d.isna().any().any()
assert not d.duplicated(["periodicity", "year", "quarter", "indicator"]).any()
d["value"] = pd.to_numeric(d["value"], errors="raise")
assert np.isfinite(d.value).all() and (d.value > 0).all()
q = d.loc[d.periodicity.eq("Quarterly")].copy()
q["period"] = pd.PeriodIndex(q.year.astype(str) + q.quarter, freq="Q")
wide = q.pivot(index="period", columns="indicator", values="value").sort_index()
sectors = ["General index", "Residential", "Commercial", "Agricultural"]
housing = ["Residential: Villa", "Residential: Apartment", "Residential: House"]
selected = sectors + housing
expected = pd.period_range("2014Q1", "2024Q4", freq="Q")
assert wide.index.equals(expected)
assert wide[selected].notna().all().all()
assert all(q.groupby("indicator").size().loc[selected] == 44)
display(
    pd.DataFrame(
        {
            "Check": [
                "Source rows",
                "Quarterly rows",
                "Annual rows",
                "Selected series",
                "Quarters per selected series",
            ],
            "Result": [
                len(d),
                len(q),
                int(d.periodicity.eq("Annually").sum()),
                len(selected),
                len(wide),
            ],
        }
    )
)
print("Source fingerprint and quality assertions: PASSED")


# %% [markdown]
# ## 11. Year-on-year index changes
# Compare each quarter with the same quarter one year earlier: `100 × (index[t] / index[t−4] − 1)`. The first four quarterly observations have no in-file prior-year comparison. These are expected unavailable changes, not missing original index values.

# %%
wide[selected].to_csv(out / "quarterly_indices_selected.csv")
yoy = 100 * (wide[selected] / wide[selected].shift(4) - 1)
yoy.to_csv(out / "quarterly_yoy_selected.csv")
latest = wide.index[-1]
summary = pd.DataFrame(
    {
        "indicator": selected,
        "quarter": str(latest),
        "index": wide.loc[latest, selected].values,
        "previous_year_index": wide.loc[latest - 4, selected].values,
        "yoy_pct": yoy.loc[latest, selected].values,
    }
)
summary.to_csv(out / "latest_index_comparison.csv", index=False)
manifest = {
    "source_url": "https://github.com/civillizard/Saudi-Real-Estate-Data/blob/main/kapsarc/KAPSARC-RE-Price-Index-2014base.csv",
    "pinned_source_url": "https://github.com/civillizard/Saudi-Real-Estate-Data/blob/aaa15d33ae831fab9a0fc007bc6112c13eeae3af/kapsarc/KAPSARC-RE-Price-Index-2014base.csv",
    "github_blob_sha": source_blob,
    "sha256": hashlib.sha256(raw).hexdigest(),
    "creator_as_listed_by_portal": "General Authority for Statistics",
    "original_portal": "https://data.kapsarc.org/explore/assets/real-estate-indices/",
    "retrieved_date": "2026-11-11",
    "rows": len(d),
    "quarterly_rows": len(q),
    "annual_rows": int(d.periodicity.eq("Annually").sum()),
    "quarters_per_selected_series": 44,
    "first_quarter": str(wide.index[0]),
    "last_quarter": str(latest),
    "unit": "Index points, 2014 = 100",
    "annual_rows_used_in_charts": False,
    "source_labels_merged": False,
    "yoy_formula": "100 * (index[t] / index[t-4] - 1)",
}
(out / "source_manifest.json").write_text(
    json.dumps(manifest, indent=2), encoding="utf-8"
)
display(summary.round(3))


# %% [markdown]
# ## 12. General index and sector charts
# Generate the general-index and sector figures from the verified quarterly table. The reference line marks the index base of 100.

# %%
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 12,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titleweight": "bold",
    }
)
purple = "#8127EB"
teal = "#19ADC2"
orange = "#F58B1F"
x = np.arange(len(wide))
ticks = np.arange(0, len(wide), 8)


def axes(title):
    f, a = plt.subplots(figsize=(8, 3.4))
    a.set_title(title, loc="left", pad=12, fontsize=12)
    a.set_ylabel("Index points (2014 = 100)")
    a.set_xticks(ticks, [str(wide.index[i].year) for i in ticks])
    a.set_xlim(0, len(wide) - 1)
    a.set_xlabel("Quarterly observations, 2014 Q1 to 2024 Q4")
    a.axhline(100, color="#9AA0A8", linestyle=":", linewidth=1)
    a.grid(axis="y", alpha=0.16)
    return f, a


f, a = axes("General real estate price index")
s = wide["General index"]
a.plot(x, s, color=purple, linewidth=2.3)
low = s.idxmin()
i = wide.index.get_loc(low)
a.scatter([i, len(s) - 1], [s.loc[low], s.iloc[-1]], color=purple, s=30, zorder=3)
a.annotate(
    f"{low}: {s.loc[low]:.2f}",
    (i, s.loc[low]),
    xytext=(10, 13),
    textcoords="offset points",
    fontsize=10,
)
a.annotate(
    f"{latest}: {s.iloc[-1]:.2f}",
    (len(s) - 1, s.iloc[-1]),
    xytext=(-110, -20),
    textcoords="offset points",
    fontsize=10,
)
a.set_ylim(78, 105)
f.tight_layout()
f.savefig(out / "figure4_general_index.png", dpi=220)
plt.close(f)
f, a = axes("Residential commercial and agricultural indices")
for name, color in zip(sectors[1:], [purple, teal, orange]):
    a.plot(x, wide[name], label=name, color=color, linewidth=2)
a.set_ylim(78, 105)
a.legend(frameon=False, ncol=3, loc="lower center", fontsize=11)
f.tight_layout()
f.savefig(out / "figure5_sector_indices.png", dpi=220)
plt.close(f)
for name in ["figure4_general_index.png", "figure5_sector_indices.png"]:
    display(Image(filename=str(out / name), width=1000))


# %% [markdown]
# ## 13. Residential property-type indices
# Plot the source Villa, Apartment and House series separately. They provide national historical context. They do not identify a particular city or establish an individual property return.

# %%
f, a = axes("Residential property types")
for name, color in zip(housing, [purple, teal, orange]):
    a.plot(x, wide[name], label=name.split(": ")[1], color=color, linewidth=2)
a.set_ylim(78, 106)
a.legend(frameon=False, ncol=3, loc="lower center", fontsize=11)
f.tight_layout()
f.savefig(out / "figure6_residential_type_indices.png", dpi=220)
plt.close(f)
display(Image(filename=str(out / "figure6_residential_type_indices.png"), width=1000))
display(summary.loc[summary.indicator.isin(housing)].round(3))


# %% [markdown]
# ## 14. Reproduction checks and execution receipt
# Compare the newly executed numeric outputs with the report package outputs. These comparisons test that moving the analysis into notebook cells preserved its calculations. The receipt records sources, versions, time and the number of historical checks.

# %%
from pandas.testing import assert_frame_equal

checks = []
transaction_files = [
    "annual_kpis.csv",
    "regional_comparison.csv",
    "class_comparison.csv",
    "quarterly_series.csv",
    "forecast_backtest.csv",
    "forecast_validation_audit.csv",
    "forecast_sensitivity.csv",
    "residential_city_comparison.csv",
]
index_files = [
    "quarterly_indices_selected.csv",
    "quarterly_yoy_selected.csv",
    "latest_index_comparison.csv",
]
for group, files, reference in [
    ("Transactions", transaction_files, PACKAGE_DIR),
    ("Indices", index_files, PACKAGE_DIR / "KAPSARC"),
]:
    for name in files:
        actual = pd.read_csv(OUTPUT_DIR / group / name)
        expected = pd.read_csv(reference / name)
        assert_frame_equal(actual, expected, check_dtype=False, rtol=1e-10, atol=1e-10)
        checks.append({"Output": name, "Comparison": "MATCH"})
display(pd.DataFrame(checks))
receipt = {
    "started_utc": started_utc,
    "completed_utc": datetime.now(timezone.utc).isoformat(),
    "execution": "Sequential execution in a fresh Jupyter Python kernel",
    "python": platform.python_version(),
    "packages": {
        "pandas": pd.__version__,
        "numpy": np.__version__,
        "matplotlib": matplotlib.__version__,
    },
    "transaction_source_sha256": transaction_summary["input_sha256"],
    "index_source_sha256": manifest["sha256"],
    "numeric_outputs_matching_report": len(checks),
    "historical_forecast_checks": transaction_summary[
        "earlier_quarters_only_checks_passed"
    ],
    "forecast_metrics": transaction_summary["metrics"],
}
(OUTPUT_DIR / "notebook_execution_receipt.json").write_text(
    json.dumps(receipt, indent=2)
)
print("Notebook analysis completed successfully.")
print("Numeric outputs matching the report:", len(checks))
print("Historical calculation checks:", receipt["historical_forecast_checks"])
print("Completed (UTC):", receipt["completed_utc"])


# %% [markdown]
# ## Interpretation and limits
# - Use the transaction KPIs to compare market activity, recorded value and median price per m² across periods and regions.
# - SMA3 is a simple historical benchmark. Its observed test errors quantify past performance, not guaranteed future accuracy.
# - Region and city comparisons describe the supplied transaction mix; they do not control for all property attributes.
# - The separate index file ends in 2024. It supports historical context, not claims about 2025–2026 index changes.
# - Estimated recommendation impacts in the report remain explicit scenarios and are not measured causal effects.
# 
# **Files:** Outputs contains regenerated tables, seven charts and the execution receipt. The original standalone analysis scripts remain in the package for traceability.

# %% [markdown]
# ## 15. Forecast model and percentage validation error
# We use a three-quarter simple moving average (SMA3) to forecast the next quarterly median transaction price per square metre. The naive benchmark repeats the last quarter. Nine rolling test quarters run from 2024Q1 to 2026Q1.
# 
# The code below recalculates MAE and MAPE from observed and predicted values and exports a result image. MAPE is an error percentage, not the probability that a prediction is correct. The comparison is historical and is not a separate untouched test after model selection.

# %%
"""Recalculate validation metrics and export a figure from saved backtest results."""
validation = pd.read_csv(OUTPUT_DIR / 'Transactions/forecast_backtest.csv')
rows = []
for model in ['SMA3', 'Naive']:
    error = (validation['actual'] - validation[model]).abs()
    ape = 100 * error / validation['actual']
    assert np.allclose(ape, validation[model + '_APE'])
    rows.append([model, error.mean(), ape.mean()])
metrics_table = pd.DataFrame(rows, columns=['Model', 'MAE SAR per m2', 'MAPE percent'])
assert len(validation) == 9
improvement = 100 * (1 - rows[0][2] / rows[1][2])
print(metrics_table.to_string(index=False, float_format=lambda x: f'{x:.4f}'))
print(f'MAPE reduction versus naive: {improvement:.2f}%')
print('Validation: 9 rolling one-quarter-ahead forecasts, 2024Q1 to 2026Q1.')
print('MAPE is percentage error, not a probability of a correct forecast.')
metrics_table.to_csv(OUTPUT_DIR / 'forecast_model_metrics.csv', index=False)
fig = plt.figure(figsize=(11, 8.5), facecolor='white')
fig.text(.06,.95,'Historical forecast validation', fontsize=22, weight='bold', color='#174B70')
fig.text(.06,.905,'Target: quarterly median transaction price per m² | Horizon: one quarter',fontsize=12)
fig.text(.06,.87,'SMA3 = mean of the preceding 3 quarterly medians; Naive = preceding quarter.',fontsize=11)
ax=fig.add_axes([.06,.62,.88,.19]); ax.axis('off')
table=ax.table(cellText=[[r[0],f'{r[1]:.2f}',f'{r[2]:.2f}%'] for r in rows],colLabels=['Model','MAE (SAR/m²)','MAPE'],cellLoc='center',loc='center')
table.auto_set_font_size(False);table.set_fontsize(13);table.scale(1,2.3)
for (r,c),cell in table.get_celld().items():
 cell.set_edgecolor('#CFDDE7');cell.set_facecolor('#174B70' if r==0 else '#F2F7FA');cell.get_text().set_color('white' if r==0 else '#172E42')
ax=fig.add_axes([.09,.25,.84,.33]);x=np.arange(len(validation))
ax.plot(x,validation.actual,'o-',label='Observed',color='#8127EB')
ax.plot(x,validation.SMA3,'s--',label='SMA3 forecast',color='#159BAD')
ax.set_xticks(x,validation.quarter,rotation=25);ax.set_ylabel('SAR per m²');ax.legend(frameon=False);ax.grid(alpha=.15)
fig.text(.06,.13,f'9 historical test quarters | MAPE reduction versus naive: {improvement:.2f}%',fontsize=12,weight='bold')
fig.text(.06,.085,'No target-quarter observations enter its forecast. Model comparison uses the same 9 quarters.',fontsize=10)
fig.text(.06,.055,'Calculated output, not a UI screenshot. Historical error does not guarantee future performance.',fontsize=10)
evidence_path=NOTEBOOK_DIR / 'Evidence/04_Forecast_Validation_Results.png'
fig.savefig(evidence_path,dpi=200);plt.close(fig)
display(Image(filename=str(evidence_path)))

