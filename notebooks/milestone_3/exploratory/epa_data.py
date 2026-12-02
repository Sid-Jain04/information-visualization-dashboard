"""Load the cleaned annual EPA CO exports into a shared notebook schema.

The Daily_CO2_YYYY.csv files contain coordinates, dates, county/state names,
and daily arithmetic means, but no AQS site IDs or county FIPS. We match the
county/state names to Census FIPS and use each coordinate pair as a stable
monitor-location key. Counts therefore describe unique locations, not AQS IDs.
Annual means use available daily rows; the new files do not carry the prior
annual completeness flags.
"""

from pathlib import Path

import pandas as pd


PROJECT_ROOT = next(
    parent for parent in Path(__file__).resolve().parents
    if (parent / "data" / "clean").is_dir()
)
DATA = PROJECT_ROOT / "data" / "clean"


def _location_key(frame):
    lat = pd.to_numeric(frame["lat"], errors="coerce").round(6)
    lon = pd.to_numeric(frame["lon"], errors="coerce").round(6)
    return lat.map(lambda value: "" if pd.isna(value) else f"{value:.6f}") + "," + lon.map(
        lambda value: "" if pd.isna(value) else f"{value:.6f}"
    )


def _county_key(values):
    names = values.astype("string").str.strip().str.casefold()
    return names.str.replace(
        r"\s+(county|parish|borough|census area|municipality|city|municipio)$", "", regex=True
    ).str.strip()


def load_epa_data():
    """Return (daily, site_year, sites) derived from Daily_CO2_YYYY.csv."""
    files = sorted(DATA.glob("Daily_CO2_*.csv"))
    if not files:
        raise FileNotFoundError(f"No Daily_CO2_YYYY.csv files found in {DATA}")

    daily = pd.concat(
        [
            pd.read_csv(
                path,
                dtype={"State Name": "string", "County Name": "string"},
                usecols=["Latitude", "Longitude", "Date Local", "Arithmetic Mean", "State Name", "County Name"],
            )
            for path in files
        ],
        ignore_index=True,
    ).rename(
        columns={
            "Latitude": "lat",
            "Longitude": "lon",
            "Date Local": "date",
            "Arithmetic Mean": "co_mean",
        }
    )
    daily["date"] = pd.to_datetime(daily["date"], errors="coerce")
    daily["co_mean"] = pd.to_numeric(daily["co_mean"], errors="coerce")
    daily["lat"] = pd.to_numeric(daily["lat"], errors="coerce")
    daily["lon"] = pd.to_numeric(daily["lon"], errors="coerce")
    daily = daily.dropna(subset=["date", "co_mean", "lat", "lon"]).copy()
    daily["year"] = daily.date.dt.year
    daily["month"] = daily.date.dt.month
    daily["quarter"] = daily.date.dt.quarter
    daily["location_id"] = _location_key(daily)
    daily["state"] = daily["State Name"].astype("string").str.strip().str.title()
    daily["county"] = daily["County Name"].astype("string").str.strip().str.title()
    daily["County Name"] = daily["county"]

    # These exports do not include FIPS, so attach it by normalized county and
    # state names from the project's Census table.
    counties = pd.read_csv(DATA / "census_2010_2025_clean.csv", dtype={"fips": "string"})
    counties["state_key"] = counties.state.astype("string").str.strip().str.casefold()
    counties["county_key"] = _county_key(counties.county)
    county_lookup = counties.drop_duplicates(["state_key", "county_key"])[
        ["state_key", "county_key", "fips"]
    ]
    daily["state_key"] = daily.state.str.casefold()
    daily["county_key"] = _county_key(daily.county)
    daily = daily.merge(county_lookup, on=["state_key", "county_key"], how="left")
    daily["fips"] = daily.fips.astype("string").str.zfill(5)
    daily = daily.drop(columns=["state_key", "county_key"])

    sites = (daily.groupby(["location_id", "fips", "state", "county", "lat", "lon"],
                           dropna=False, as_index=False)
        .agg(first_date=("date", "min"), last_date=("date", "max"), days=("date", "nunique")))
    site_year = (daily.groupby(["location_id", "fips", "state", "county", "lat", "lon", "year"],
                               dropna=False, as_index=False)
        .agg(co_mean=("co_mean", "mean"), days=("date", "nunique")))
    return daily, site_year, sites


def load_context_data():
    """Load project context tables, with FIPS retained as zero-padded strings."""
    weather = pd.read_csv(DATA / "weather_county_month_clean.csv", dtype={"fips": "string"})
    census = pd.read_csv(DATA / "census_2010_2025_clean.csv", dtype={"fips": "string"})
    area = pd.read_csv(DATA / "county_land_area_2010.csv", dtype={"fips": "string"})
    for frame in (weather, census, area):
        frame["fips"] = frame.fips.str.zfill(5)
    return weather, census, area
