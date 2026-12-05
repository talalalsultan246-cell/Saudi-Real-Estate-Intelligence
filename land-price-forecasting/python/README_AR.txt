DSC542 - supplementary Python replication files

Main script: reproduce_advanced_models.py
Input: quarterly_data.csv (44 quarterly observations)
Saved result references: model_comparison.csv, forecast_values_test.csv

Requirements: Python 3 with numpy and statsmodels.
Install: pip install numpy statsmodels
Run in this folder: python reproduce_advanced_models.py

Important limitations:
- This script reproduces seven named forecasting routines per land-use series (21 sector/routine outputs).
- It does not reproduce all 30 specification entries per land-use series reported in the expanded comparison.
- These Python forecasts are not native SPSS output and may differ from native SPSS fit settings.
- The output is printed to the terminal; the script does not write a new CSV on its own.
