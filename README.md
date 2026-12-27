# Comparative Analysis and Evaluation of Electricity Consumption Forecasting Models in Lithuania

**Student:** Sourav Kumar Jha  
**Programme:** Informatics in Data Analysis, Klaipėda University  
**Supervisor:** Dalia Baziuke

## Research purpose
Compare statistical and machine-learning approaches for short-term forecasting of Lithuania's national electricity load: seasonal-naive, ETS, SARIMA, Random Forest and gradient-boosted trees. Planned horizons: 1, 24 and 168 hours.

## Data sources
- Primary: [Litgrid actual national electricity consumption](https://www.litgrid.eu/sistemos-duomenys?data-set-category=vartojimas&data-sets=192)
- Cross-check: [ENTSO-E Transparency Platform](https://transparency.entsoe.eu/)

Verify the target definition, unit (MW versus interval MWh), timezone, interval and coverage before modelling. Do not combine source series until definitions are reconciled.

## Current evidence status
The proposal documents a preliminary extract of 59 quarter-hour observations from 26 December 2026, 00:00–14:30. This incomplete sample is for source-format inspection only. It is not a training dataset and does not support model-accuracy claims or a winning-model conclusion. Empirical results remain pending.

## Structure
- `data/`: data provenance and storage guidance
- `docs/`: data dictionary and evaluation protocol
- `src/eda.py`: data audit and exploratory figures
- `src/benchmark.py`: initial leakage-conscious tree-model benchmark scaffold
- `outputs/`: generated metrics and charts

## Setup
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Place a permitted CSV at `data/raw/litgrid_load.csv` with `timestamp` and `actual_load` columns, after verifying the source unit and hourly frequency.

```bash
python src/eda.py --input data/raw/litgrid_load.csv --timestamp timestamp --target actual_load
python src/compare_models.py --input data/raw/litgrid_load.csv --timestamp timestamp --target actual_load --origins 12

```

The benchmark script is an initial scaffold, not the complete ETS/SARIMA and fixed multi-horizon experiment. Complete and validate the protocol before reporting thesis results. Keep chronological ordering, use common test origins, and report MAE/RMSE (MW) and sMAPE (%).

## Academic integrity
No synthetic data or invented results are included. The student must verify all sources, data, code, calculations, interpretations and the current KU AI-use declaration requirements.
