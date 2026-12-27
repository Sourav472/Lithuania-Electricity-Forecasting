# Comparative Analysis and Evaluation of Electricity Consumption Forecasting Models in Lithuania

**Student:** Sourav Kumar Jha  
**Programme:** Informatics in Data Analysis, Klaipėda University  
**Supervisor:** Dalia Baziuke

## Research purpose
Compare five forecasting approaches for Lithuania's national electricity load: seasonal-naive, ETS, SARIMA, Random Forest and gradient-boosted trees. Planned point-forecast horizons are +1, +24 and +168 hours.

## Data sources
- **Primary:** Litgrid actual national electricity consumption. The Lithuanian Open Data Portal lists the actual-load CSV/API/XML resource as [dataset 2543](https://data.gov.lt/datasets/2543/?resource_version=50), public under CC BY 4.0. The portal describes the indicator as national generation + imports − exports − Kruonis pumped-storage demand.
- **Cross-check:** [ENTSO-E Transparency Platform](https://transparency.entsoe.eu/).

Check source definition, MW versus interval MWh, timezone, resolution and coverage before modelling. See [data acquisition instructions](docs/data-acquisition.md). Do not combine source series until definitions are reconciled.

## Evidence status
The proposal's 59 quarter-hour observations from 26 December 2026, 00:00–14:30 are a preliminary source-inspection sample only. They are not a training dataset. The complete historical CSV has not yet been downloaded into this repository, so no model accuracy scores or winning-model claims are reported.

## Repository structure
- `data/`: source-data provenance and storage guidance
- `docs/data-acquisition.md`: official download instructions
- `docs/data-dictionary.md`: planned variables and validation
- `docs/evaluation-protocol.md`: horizons, metrics and time-aware evaluation
- `docs/report-status.md`: evidence-based completion checklist
- `src/eda.py`: dataset audit and exploratory charts
- `src/compare_models.py`: common-origin five-model comparison for 1/24/168-hour point horizons
- `outputs/`: generated audit, predictions, metrics and charts (after data is supplied)

## Setup
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

After downloading and verifying the Litgrid CSV, preserve the original in `data/raw/` and prepare a complete hourly file with `timestamp,actual_load` columns. Do not silently fill missing intervals or ignore daylight-saving transitions.

```bash
python src/eda.py --input data/raw/litgrid_load.csv --timestamp timestamp --target actual_load
python src/compare_models.py --input data/raw/litgrid_load.csv --timestamp timestamp --target actual_load --origins 12
```

The comparison script writes a dataset audit, forecast-level predictions, MAE/RMSE/sMAPE summaries and charts. Its model specifications are initial reproducible baselines; document any tuning and sensitivity checks before thesis submission.

## Academic integrity
No synthetic data or invented results are included. Empirical conclusions must be based on the verified historical dataset and held-out predictions. The student must verify all sources, calculations, interpretations and the current KU AI-use declaration requirements.
