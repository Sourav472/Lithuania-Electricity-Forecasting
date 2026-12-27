# Final empirical update (27 December 2026)

## Dataset and audit
The uploaded Litgrid export contains 29,161 CSV rows with fields `id,value,ltu,utc`. Analysis uses `utc` as the canonical timestamp and `value` as MW. Coverage is 2023-01-01 00:00 UTC through 2026-04-30 00:00 UTC. Three duplicate UTC timestamps were averaged. Four missing hourly timestamps were identified; isolated gaps were interpolated for the baseline series. No null load values were present in the original file. The actual coverage is 2023–2026, not the originally proposed 2019–2025 interval.

## Final five-model experiment
A common-origin rolling evaluation used 12 origins spaced approximately 30 days apart, from 2025-05-05 through 2026-03-31. For each origin, point forecasts were evaluated at 1, 24 and 168 hours ahead. Each model therefore has 12 test targets per horizon. Models: Seasonal Naive (168-hour lag), ETS, SARIMA, Random Forest and Gradient Boosting.

- ETS: additive damped trend and additive daily seasonality (period 24), fitted on the previous 60 days.
- SARIMA: (1,0,0)(1,0,0,24) with a constant, fitted on the previous 14 days.
- Random Forest and Gradient Boosting: lag features 1, 2, 3, 24, 48, 72, 168 and 336 hours plus hour, weekday, month and weekend; up to 180 days of training, sampled every six hours.
- Metrics: MAE and RMSE in MW; sMAPE in percent. These are endpoint forecasts at the stated lead time, not average errors over every intermediate hour.

## Final metrics
See `results/final_metrics_12_monthly_origins.csv` for the full metrics table. Best RMSE by horizon:

| Horizon | Best model | MAE (MW) | RMSE (MW) | sMAPE |
|---:|---|---:|---:|---:|
| 1 h | SARIMA | 5.92 | 7.00 | 0.56% |
| 24 h | Random Forest | 17.82 | 22.51 | 1.62% |
| 168 h | Random Forest | 15.45 | 18.11 | 1.40% |

Gradient Boosting was close at 24 h (RMSE 23.44 MW) and 168 h (22.59 MW). ETS was competitive at 1 h (RMSE 12.16 MW), but less accurate at longer horizons in this specification. SARIMA performed poorly at 24 h and 168 h relative to the tree models.

## Interpretation and limitations
The comparison is complete for the selected 12 monthly origins and five model specifications. SARIMA ranked first at 1 h; Random Forest ranked first at 24 h and 168 h. No single method dominates all horizons.

This remains an exploratory backtest, not a definitive production benchmark. There are only 12 origins per horizon; they are monthly rather than weekly/daily and cannot represent every unusual demand event. The SARIMA specification is compact and uses a 14-day fitting window; ETS models only a daily seasonal cycle. Tree models use load lags and calendar features but no weather, holidays, prices or generation-mix predictors. More rolling origins, residual diagnostics, an untouched final test period, and exogenous-variable experiments are recommended before making broad claims. Hyperparameter tuning should remain inside the training period.

## Reproducibility
- `results/initial_metrics.csv`: initial four-origin experiment (retained for audit trail).
- `results/final_metrics_12_monthly_origins.csv`: final 15-row metrics table.
- `results/final_predictions_12_monthly_origins.csv`: all 180 forecasts.
- `results/evaluation_origins.csv`: the twelve evaluation origins.
- `results/final_model_comparison_rmse.png` and `results/final_model_comparison_mae.png`: final comparison charts.

The original `Bachelor-Thesis` repository was not modified.
