# Research completion tracker

| Requirement | Status | Evidence / remaining action |
|---|---|---|
| Research topic, problem and literature | Included in report | Check final references and supervisor approval |
| Research questions and methodology | Included in report | Keep aligned with experiment protocol |
| Tables, charts and workflow | Included in report | Replace preliminary-only visuals with full-data EDA after acquisition |
| GitHub repository and code | Added | `src/compare_models.py` implements five model families and 1/24/168-hour point horizons |
| Complete historical Litgrid dataset | Public source identified; file not yet downloaded into project | Download actual-load CSV from data.gov.lt dataset 2543 and commit source log/raw file where permitted |
| Full model experiments and actual results | Not yet run | Requires verified hourly CSV; run `src/compare_models.py` |
| Final empirical conclusions | Not yet supportable | Write only after examining held-out metrics and diagnostics |

## Data-source discovery
The Lithuanian Open Data Portal identifies Litgrid's *Faktinis nacionalinis elektros energijos vartojimas (MW)* (dataset 2543) as a public CSV/API/XML resource under CC BY 4.0. The portal describes the indicator as national generation + imports − exports − Kruonis pumped-storage demand. See [dataset 2543](https://data.gov.lt/datasets/2543/?resource_version=50). The live CSV bytes were not retrievable in the current execution environment, so this repository does not pretend the full time series has been acquired.

## Empirical completion gate
The full analysis is blocked until the source CSV is placed in `data/raw/`, its schema/unit/timezone/frequency are verified, and an hourly series is prepared with an auditable aggregation rule. The 59-observation sample from 26 December 2026 is not sufficient for the intended 2019–2025 analysis.

## Run after data preparation
```bash
python src/eda.py --input data/raw/litgrid_load.csv --timestamp timestamp --target actual_load
python src/compare_models.py --input data/raw/litgrid_load.csv --timestamp timestamp --target actual_load --origins 12
```

Outputs: `outputs/dataset_audit.csv`, `outputs/forecast_predictions.csv`, `outputs/model_comparison.csv`, `outputs/rmse_by_horizon.png`, and actual-vs-predicted scatter plots. These are generated only when a valid complete hourly input is supplied.
