# Execution and review guide

## Power BI Desktop (original PBIX required)

Open the original PBIX, inspect data source settings, and reconnect to the exact consolidated snapshot. Refresh only a working copy. Confirm 25 quarters (2020Q1–2026Q1), 1,439,706 distinct references, and 42,518 in 2025Q2. Inspect active single-direction one-to-many relationships from DimDate, DimLocation and DimPropertyClass to FactSales. Check 2025 national count 201,556, compare Riyadh and Asir, drill down Asir → city → district, and reset filters. Review the Asir_Analyst role in Desktop; this is not production security validation. The original DAX measures are available in [MEASURES.dax](../powerbi/MEASURES.dax); PBIX and Power Query source remain pending.

## Python

Follow [reference implementation instructions](../python/README.md) using the exact regional quarterly aggregate input. The original RF script and requirements are now available in [python/original](../python/original/); the exact input snapshot is still required. The [original transaction notebook](../notebooks/README.md) is a different analysis and requires its original inputs. Do not interpret the reference script as a replication of the archived RF results without running it against the original data.

## Evidence

[Reported results](../results/README.md), [data model](data-and-model.md), [governance](governance.md), [artifact inventory](artifact-inventory.md).


Recovery update: [original RF source](../python/original/MIS521_Group2_Random_Forest_Forecasting.py), [dependencies](../python/original/requirements.txt), and [DAX measures](../powerbi/MEASURES.dax) are now available. Native execution has not been repeated.
