# Selected model verification

The new utility [verify_selected_models.py](../python/verify_selected_models.py) independently checks the three final selected models from the archived six-decimal quarterly CSV. It fits only the first 36 quarters and uses recursive predictions for future lagged inputs. Run it after installing NumPy.

| Sector | Published RMSE (full precision inputs) | Recomputed RMSE (six-decimal CSV) |
|---|---:|---:|
| Residential | 2.541828 | 2.541828333 |
| Commercial | 1.744493 | 1.744493733 |
| Agricultural | 1.218033 | 1.218032599 |

The difference is below 0.000002 index points, including source rounding. This check does not reproduce the entire candidate set or native SPSS runs, and does not provide a new independent test period.

The original reports and spreadsheet/SPSS outputs are retained separately in the linked project archive.
