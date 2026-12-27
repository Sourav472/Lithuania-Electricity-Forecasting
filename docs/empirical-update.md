# Final empirical update (27 December 2026)

## Dataset and audit
The uploaded Litgrid export contains 29,161 CSV rows with fields `id,value,ltu,utc`. Analysis uses `utc` as the canonical timestamp and `value` as MW. Coverage is 2023-01-01 00:00 UTC through 2026-04-30 00:00 UTC. Three duplicate UTC timestamps were averaged. Four missing hourly timestamps were identified; isolated gaps were interpolated for the baseline series. No null load values were present in the original file. Actual coverage is 2023–2026, not the originally proposed 2019–2025 interval.

## Final five-model experiment
Twelve rolling forecast origins were selected at approximately 30-day intervals, from 2025-05-05 through 2026-03-31. Point forecasts were evaluated at 1, 24 and 168 hours ahead, with twelve test targets per model and horizon. Methods: Seasonal Naive (168-hour lag), ETS, SARIMA, Random Forest and Gradient Boosting.

- ETS: additive damped trend and additive daily seasonality (period 24), fitted on the previous 60 days.
- SARIMA: (1,0,0)(1,0,0,24) with a constant, fitted on the previous 14 days.
- Random Forest and Gradient Boosting: lags 1, 2, 3, 24, 48, 72, 168 and 336 hours plus hour, weekday, month and weekend; up to 180 days of training, sampled every six hours.
- Crucial leakage control: tree forecasts were generated recursively; after the origin, lag features use the model's earlier predictions, never actual future load values.
- Metrics: MAE and RMSE in MW and sMAPE in percent. Scores refer to the endpoint at each lead time, not average error over all intermediate hours.

## Final metrics
See `results/final_metrics_12_monthly_origins.csv` for all 15 model/horizon combinations. Best RMSE by horizon:

| Horizon | Best model | MAE (MW) | RMSE (MW) | sMAPE |
|---:|---|---:|---:|---:|
| 1 h | SARIMA | 5.92 | 7.00 | 0.56% |
| 24 h | Gradient Boosting | 70.88 | 84.20 | 6.13% |
| 168 h | Seasonal Naive (168h) | 66.92 | 94.83 | 5.66% |

At 24 h, ETS has the lowest MAE (66.62 MW) but higher RMSE (100.57 MW) than Gradient Boosting. At 168 h, ETS is second by RMSE (103.72 MW). Random Forest is less accurate at the longer horizons under recursive forecasting.

## Interpretation and limitations
The five-model comparison is complete for the selected twelve monthly origins and three forecast horizons. SARIMA ranks first at 1 h, Gradient Boosting at 24 h, and the weekly seasonal-naive benchmark at 168 h. No single method dominates every horizon.

This is an exploratory backtest, not a definitive production benchmark. There are only twelve origins per horizon; they are monthly rather than weekly/daily and cannot represent every unusual demand event. The SARIMA specification is compact and uses a 14-day fitting window; ETS models only a daily seasonal cycle. Tree models use load lags and calendar features but no weather, holidays, prices or generation-mix predictors. More rolling origins, residual diagnostics, an untouched final test period, and exogenous-variable experiments are recommended before broad conclusions. Hyperparameter tuning should remain inside the training period.

## Reproducibility
- `results/initial_metrics.csv`: initial four-origin experiment (retained for audit trail).
- `results/final_metrics_12_monthly_origins.csv`: final 15-row metrics table.
- `results/evaluation_origins.csv`: twelve evaluation origins.
- Final prediction-level output and comparison figures are included in the downloadable analysis bundle.

The original `Bachelor-Thesis` repository was not modified.
