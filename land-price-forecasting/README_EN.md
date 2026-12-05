# Business Forecasting Project | Saudi Land Price Indices

**Portfolio author: Talal bin Ibrahim Alsultan** · SPSS · Python · Excel · Decision Sciences

[Arabic detailed case study](README.md) · [Complete illustrated SPSS workflow](docs/SPSS-guide.md)

## Executive overview

This applied forecasting project compares quarterly Saudi land-use indices for residential, commercial and agricultural land. From an initial five-method comparison, the analysis expanded to 30 specification entries per sector, plus separately documented native SPSS Holt-Winters fits and decomposition evidence. The central design principle is to rank genuine fixed-origin forecast error rather than in-sample model fit.

![Historical indices](assets/historical-indices.svg)

44 observations per series (2014Q1–2024Q4); 36 training quarters through 2022Q4 and eight fixed-origin holdout quarters through 2024Q4. Source: archived KAPSARC/GASTAT 2014-base series. Indices are not prices in SAR.

## Model development and performance

The staged comparison progressed from 5 to 7, 17, 23 and 30 specifications, expanding benchmarks, moving averages and smoothing, time transformations, then lagged and seasonal regression. Native SPSS Expert Modeler selected ARIMA(1,1,0), SARIMA(0,2,0)(0,0,1)4 and Holt for the respective series.

| Forecasting method | Residential | Commercial | Agricultural |
|---|---:|---:|---:|
| Naive | 3.8648 | 1.9101 | 1.2841 |
| Seasonal Naive | 3.8302 | 1.8917 | 1.2184 |
| Recursive MA(4) | 3.8462 | 1.8569 | 1.2240 |
| Linear time trend | 10.2330 | 7.2894 | 1.7850 |
| Native SPSS Expert Modeler | 4.1340 | 2.7126 | 1.7701 |
| Native Holt-Winters Additive | 4.8515 | 3.4206 | 1.7631 |
| Native Holt-Winters Multiplicative | 5.0787 | 2.4640 | 1.7547 |
| Expanded comparison leader | **2.541828** | **1.744493** | **1.218033** |

![Selected model versus benchmark](assets/selected-vs-naive.svg)

Selected RMSE: residential Lag Seasonal Trend 2.541828, commercial Lag Seasonal Trend 1.744493, agricultural Log Time 1.218033. The agricultural lead over Seasonal Naive is negligible (0.0306%). The holdout was reused during model selection; rankings are retrospective, not an untouched validation.

## Native SPSS evidence

![Original SPSS evidence 3](assets/spss/03-time-series-modeler.jpg)

![Original SPSS evidence 6](assets/spss/06-additive-model-statistics.jpg)

![Original SPSS evidence 8](assets/spss/08-native-forecast-chart.jpg)

![Original SPSS evidence 15](assets/spss/15-model-comparison.jpg)

The [Arabic detailed case study](README.md) includes all 16 original screenshot extracts from the illustrated SPSS guide, and the [workflow guide](docs/SPSS-guide.md) explains training window, models, diagnostics, saving and troubleshooting.

## Project evidence and limitations

[Quarterly data](python/quarterly_data.csv) · [Python subset replication](python/reproduce_advanced_models.py) · [Independent selected-model verification](python/verify_selected_models.py) · [Native syntax](spss/syntax/) · [Archived supplementary comparisons](python/model_comparison.csv).

The projections for 2025–2026 originate at 2024Q4, are conditional index-point paths, and are not current forecasts or calibrated intervals. Some selected-model residual dependence remains. This portfolio presentation credits Talal as its author and preserves the original collaborative authorship in the source documents; documents containing university identifiers are not republished.
