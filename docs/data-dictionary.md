# Data dictionary (planned)

| Field | Type | Role | Validation |
|---|---|---|---|
| `timestamp` | datetime | Time index | Parse using source timezone; check duplicates, gaps and daylight-saving transitions |
| `actual_load` | numeric | Target | Confirm MW versus MWh from source metadata; inspect invalid values and outliers |
| `hour`, `weekday`, `month` | integer/category | Calendar features | Derive after timezone normalization |
| `lag_1`, `lag_24`, `lag_168` | numeric | Lag features | Shift before fitting; use only information available at forecast time |

Weather predictors are optional and may be used only when values represent information available at forecast issue time. Historical observed weather is not an operational weather forecast.
