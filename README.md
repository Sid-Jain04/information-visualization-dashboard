# Carbon Monoxide (CO) Dashboard

County-level view of where carbon monoxide is measured in the U.S., what monitors recorded (2015–2025), and how confident we can be. Built on EPA AQS daily data, U.S. Census population and county land area, and NOAA daily weather.

## Project layout

```
data/                     clean/ and archive_v1/ are in git; raw/ is not (see "Getting the data")
  raw/epa/                EPA AQS daily CO files, daily_42101_2015.csv … 2026.csv
  raw/census/             Census county population, 2010–2020 and 2020–2025
  raw/weather/            NOAA Global Summary of the Day, one folder per year
  clean/                  pipeline outputs used by the analysis and dashboard
  archive_v1/             superseded v1 EPA data (shown to stakeholders in Rounds 1–2)

pipeline/                 cleaning: raw → data/clean (run in order)
  01_epa_cleaning.ipynb       EPA v2: 1-hour series, AQS site IDs, quarterly completeness
  02_census_cleaning.ipynb    combines the two Census files
  03_weather_cleaning.ipynb   NOAA stations → county-month (downloads county shapes from census.gov)

analysis/                 Phase 2 stakeholder analysis (record of the rounds)
  notebooks/              round1_* briefing pack, round2_glibble, round2_gork, round3_gooper
  notebooks/archive/      epa_cleaning_v1 (superseded)
  figures/                charts shared in each round
  notes/                  round write-ups: requests, statuses, challenges, decisions

dashboard/                final project
  epa_map_prototype.ipynb early map prototype (still on v1 data)
```

## Run order

1. `pipeline/01_epa_cleaning.ipynb`, `02_census_cleaning.ipynb`, `03_weather_cleaning.ipynb`
2. Analysis (optional, reproduces the stakeholder rounds): `round1_*`, then `round2_glibble` (writes the v1 site-year file used by `round2_gork`), then `round3_gooper`
3. Dashboard work reads only from `data/clean/`

## Getting the data

`data/clean/` is committed, so the site, the dashboard build, and the analysis notebooks work after cloning. Only re-running the cleaning pipeline needs the raw files below (about 15 GB, not in git). The v1 daily files in `data/archive_v1/epa_daily_v1/` are identical to `data/clean/Daily_CO2_*.csv` and are not committed.

- **EPA:** https://aqs.epa.gov/aqsweb/airdata/download_files.html → Daily Data → Criteria Gases → CO (42101), 2015–2026 → unzip into `data/raw/epa/`
- **Census:** county population estimates 2010–2020 and 2020–2025 → `data/raw/census/`
- **NOAA:** https://www.ncei.noaa.gov/data/global-summary-of-the-day/archive/ → `data/raw/weather/<year>/`
- `data/clean/county_land_area_2010.csv` and `oregon_counties_2010.geojson` come from the Census 2010 county boundary file (`CENSUSAREA`), via github.com/plotly/datasets.
