# Evaluation protocol

## Target and frequency
Use Litgrid actual national electricity consumption as the primary target. Verify definition, unit, original interval and timezone before aggregation. Retain original observations and document the hourly conversion rule.

## Candidate methods
1. Seasonal-naive benchmark.
2. Exponential smoothing (ETS).
3. Seasonal ARIMA (SARIMA).
4. Random Forest regression.
5. Gradient-boosted trees.

## Horizons
1 hour; 24 hours; 168 hours (seven days).

## Validation
Use chronological training, validation and test partitions, supplemented by rolling-origin evaluation. Every model must use identical forecast origins and target observations. Tune only within training/validation data. Never randomly shuffle time-series observations.

## Metrics
MAE and RMSE in MW; sMAPE as a supplementary percentage metric with zero-denominator handling documented. Report by horizon and, where sample size permits, season/day type/peak period.

## Reporting rule
No model ranking, accuracy number or empirical conclusion should be reported until the complete historical dataset has been downloaded, audited, modelled and evaluated. The preliminary 59-observation sample is insufficient.
