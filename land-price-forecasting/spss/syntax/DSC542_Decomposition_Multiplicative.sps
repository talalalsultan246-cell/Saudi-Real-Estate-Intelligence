* Encoding: UTF-8.

* DSC 542 - Classical Multiplicative Decomposition.
* Saudi Land Price Indices.
* Training: 2014Q1 to 2022Q4 (36 cases).
* Holdout: 2023Q1 to 2024Q4 (8 cases).
* Quarterly periodicity: 4.

DATASET ACTIVATE DataSet1.

FILTER OFF.

USE 1 THRU 36.

TSET NEWVAR=ALL.

SEASON VARIABLES=Residential Commercial Agricultural
 /MODEL=MULTIPLICATIVE
 /MA=CENTERED
 /PERIOD=4.

