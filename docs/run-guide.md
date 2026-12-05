# Execution and review guide

## Power BI Desktop (original PBIX required)

Open the original PBIX, inspect data source settings, and reconnect to the exact consolidated snapshot. Refresh only a working copy. Confirm 25 quarters (2020Q1–2026Q1), 1,439,706 distinct references, and 42,518 in 2025Q2. Inspect active single-direction one-to-many relationships from DimDate, DimLocation and DimPropertyClass to FactSales. Check 2025 national count 201,556, compare Riyadh and Asir, drill down Asir → city → district, and reset filters. Review the Asir_Analyst role in Desktop; this is not production security validation. The original PBIX and exact Power Query/DAX source are not available in this repository.

## Python

Follow [reference implementation instructions](../python/README.md) using the exact regional quarterly aggregate input. The original RF execution archive is not available. The [original transaction notebook](../notebooks/README.md) is a different analysis and requires its original inputs. Do not interpret the reference script as a replication of the archived RF results without running it against the original data.

## Evidence

[Reported results](../results/README.md), [data model](data-and-model.md), [governance](governance.md), [artifact inventory](artifact-inventory.md).
