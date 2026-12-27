# Empirical update (27 December 2026)

## Dataset received and audited
The uploaded Litgrid export contains 29,161 CSV rows with fields `id,value,ltu,utc`. Analysis uses `utc` as the canonical timestamp and `value` as MW. Coverage: 2023-01-01 00:00 UTC through 2026-04-30 00:00 UTC. Three duplicate UTC timestamps were averaged. Four missing hourly timestamps were identified; isolated gaps were interpolated for the baseline series. No null load values were present in the original file.

This is not the originally planned 2019–2025 interval. The empirical study must describe the actual 2023–2026 coverage.

## Initial benchmark (exploratory, not final)
Four rolling forecast origins in the final 28 days were used, with endpoint horizons of 1, 24 and 168 hours. Tree models use lagged load and calendar predictors. Metrics are in `results/initial_metrics.csv`.

| Horizon | Lowest RMSE among tested models | RMSE (MW) | MAE (MW) | sMAPE |
|---:|---|---:|---:|---:|
| 1 h | Gradient Boosting | 30.78 | 22.00 | 1.81% |
| 24 h | Random Forest | 31.60 | 28.97 | 2.44% |
| 168 h | Random Forest | 61.70 | 53.02 | 4.51% |

Only Seasonal Naive, Random Forest and Gradient Boosting completed in the initial run. ETS and SARIMA did not complete within the available runtime and have no reported scores. Four origins are too few for definitive conclusions. This status must not be described as a completed five-model comparison.

## Files
- `results/initial_metrics.csv`: metrics from the initial four-origin experiment.
- `data/README.md`: source/data handling notes.

## Remaining work
Complete ETS and SARIMA runs; expand rolling-origin backtesting across seasons; review duplicate and gap treatment; add final forecast plots and error analysis; then update thesis conclusions. The existing `Bachelor-Thesis` repository is not part of this project and must remain untouched.
