# Acquiring the actual-load dataset

## Official source
The Lithuanian Open Data Portal lists Litgrid's **Faktinis nacionalinis elektros energijos vartojimas (MW)** (Actual national electricity consumption) as an open CSV/API/XML resource. Dataset page: https://data.gov.lt/datasets/2543/?resource_version=50

The portal describes the indicator as national generation + imports − exports − Kruonis pumped-storage demand. The resource is public and marked CC BY 4.0. Litgrid's system-data page also offers downloadable CSV/XLSX/JSON and chart exports: https://www.litgrid.eu/en/system-data?data-set-category=consumption

## Download steps
1. Open the data.gov.lt dataset page above.
2. In **Duomenų pateiktys**, choose the CSV distribution for actual national electricity consumption, not the forecasted-consumption dataset.
3. Download the file and preserve the original unchanged under `data/raw/`.
4. Record the download date, exact distribution URL, coverage, timezone, timestamp interval, field names and licence attribution in `data/source-log.md`.
5. Check whether timestamps are 15-minute, hourly or finer. Verify that the target is MW average power rather than MWh interval energy.
6. If converting to hourly, retain raw records and document the aggregation rule. Do not average interval MWh as if it were MW.
7. Normalize timestamps consistently and audit daylight-saving changes, gaps, duplicates, negative/impossible values and revisions.
8. Prepare an hourly CSV with columns `timestamp,actual_load` only after all transformations have been documented.

## Important scope check
The portal's dataset record is public and provides a CSV distribution, but the live download bytes were not retrievable in this execution environment. Therefore no historical dataset is committed here and no model scores are claimed. Upload the downloaded CSV into `data/raw/` or attach it in the ChatGPT conversation to run the experiment.

## Citation
AB Litgrid, *Faktinis nacionalinis elektros energijos vartojimas (MW)*, Lithuanian Open Data Portal, dataset 2543, CC BY 4.0. Cite the retrieval date and distribution version used in the final thesis.
