* Encoding: UTF-8.

* DSC 542 - Classical Additive Decomposition.
* Saudi Land Price Indices.
* Training: 2014Q1 to 2022Q4.
* Quarterly periodicity = 4.
* Holdout cases are excluded from estimation.

DATASET ACTIVATE DataSet1.

FILTER OFF.
USE 1 THRU 36.

TSET NEWVAR=ALL.

SEASON VARIABLES=Residential Commercial Agricultural
 /MODEL=ADDITIVE
 /MA=CENTERED
 /PERIOD=4.

