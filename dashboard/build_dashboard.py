import json
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
from bokeh.embed import file_html
from bokeh.layouts import column, row
from bokeh.models import (
    AutocompleteInput,
    Button,
    ColorBar,
    ColumnDataSource,
    CustomJS,
    Div,
    HoverTool,
    InlineStyleSheet,
    LinearColorMapper,
    Range1d,
    Select,
    Slider,
    Span,
    TabPanel,
    Tabs,
    TapTool,
    WMTSTileSource,
)
from bokeh.palettes import Viridis256
from bokeh.plotting import figure
from bokeh.resources import CDN
from bokeh.transform import transform


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "clean"
SITE_YEAR_FILE = ROOT / "data" / "clean" / "epa_site_year_v2.csv"
CENSUS_FILE = ROOT / "data" / "clean" / "census_2010_2025_clean.csv"
WEATHER_FILE = ROOT / "data" / "clean" / "weather_county_month_clean.csv"
COUNTY_SHAPES_FILE = ROOT / "dashboard" / "us_counties.geojson"
HEADER_FILE = ROOT / "src" / "header.html"
OUTPUT_FILE = ROOT / "src" / "bokeh_dashboard.html"
DEFAULT_YEAR = 2025
FIRST_TREND_YEAR = 2015
LAST_TREND_YEAR = 2025
EXCLUDED_AREAS = {
    "American Samoa",
    "Guam",
    "Commonwealth of the Northern Mariana Islands",
}
MERCATOR_WORLD_WIDTH = 2 * np.pi * 6378137

# Site style (matches src/style.css)
FONT = "Arial, sans-serif"
TEXT_COLOR = "#202b35"
MUTED_COLOR = "#4b5965"
TEXT_STYLE = {"font-family": FONT, "color": TEXT_COLOR}
WIDGET_CSS = InlineStyleSheet(css=f":host {{ font-family: {FONT}; color: {TEXT_COLOR}; }}")


def to_mercator(lon, lat):
    radius = 6378137
    x = radius * np.radians(lon)
    y = radius * np.log(np.tan(np.pi / 4 + np.radians(lat) / 2))
    return float(x), float(y)


def lower48_view():
    """Map view that frames the lower 48 states instead of the whole world extent."""
    min_x, min_y = to_mercator(-126, 23)
    max_x, max_y = to_mercator(-65, 50)
    return {"min_x": min_x, "max_x": max_x, "min_y": min_y, "max_y": max_y}


def style_plot(plot):
    """Use the site's font and text colors on titles, axes, and labels."""
    plot.title.text_font = FONT
    plot.title.text_color = TEXT_COLOR
    plot.title.text_font_size = "15px"
    plot.axis.axis_label_text_font = FONT
    plot.axis.axis_label_text_color = MUTED_COLOR
    plot.axis.axis_label_text_font_style = "normal"
    plot.axis.major_label_text_font = FONT
    plot.axis.major_label_text_color = MUTED_COLOR
    plot.outline_line_color = None
    return plot


def normalize_name(value):
    value = unicodedata.normalize("NFKD", str(value))
    value = value.encode("ascii", "ignore").decode("ascii").casefold()
    value = re.sub(r"\bsaint\b", "st", value)
    value = re.sub(
        r"\bcity and borough\b",
        " ",
        value,
    )
    value = re.sub(
        r"\b(county|parish|borough|census area|municipality|municipio|of|the|and)\b",
        " ",
        value,
    )
    return re.sub(r"[^a-z0-9]", "", value)


def county_outer_rings(feature):
    properties = feature["properties"]
    geometry = feature["geometry"]
    if geometry["type"] == "Polygon":
        polygons = [geometry["coordinates"]]
    elif geometry["type"] == "MultiPolygon":
        polygons = geometry["coordinates"]
    else:
        return []

    rings = []
    for polygon in polygons:
        ring = polygon[0]
        xs = [point[0] for point in ring]
        ys = [point[1] for point in ring]
        if properties["state"] == "Alaska" and sum(xs) / len(xs) > 0:
            xs = [x - MERCATOR_WORLD_WIDTH for x in xs]
        rings.append((xs, ys))
    return rings


def available_data_years():
    years = []
    for path in DATA_DIR.glob("Daily_CO2_*.csv"):
        match = re.fullmatch(r"Daily_CO2_(\d{4})", path.stem)
        if match:
            years.append(int(match.group(1)))
    return sorted(years)


def load_counties(data_years, population_by_geoid):
    metrics_by_year = {}
    monthly_co = []
    for year in data_years:
        data_file = DATA_DIR / f"Daily_CO2_{year}.csv"
        readings = pd.read_csv(
            data_file,
            usecols=["Date Local", "Arithmetic Mean", "State Name", "County Name"],
        ).dropna(subset=["Arithmetic Mean", "State Name", "County Name"])
        monthly_readings = readings.copy()
        readings = readings.groupby(
            ["State Name", "County Name"], as_index=False
        ).agg(
            MeanCO=("Arithmetic Mean", "mean"),
            MaxCO=("Arithmetic Mean", "max"),
            DailyRecords=("Arithmetic Mean", "count"),
        )
        metrics_by_year[year] = {
            (
                normalize_name(row["State Name"]),
                normalize_name(row["County Name"]),
            ): (row["MeanCO"], row["MaxCO"], row["DailyRecords"])
            for row in readings.to_dict("records")
        }
        monthly_readings["Date Local"] = pd.to_datetime(
            monthly_readings["Date Local"], errors="coerce"
        )
        monthly_readings = monthly_readings.dropna(subset=["Date Local"])
        monthly_readings["Month"] = monthly_readings["Date Local"].dt.month
        monthly = monthly_readings.groupby(
            ["State Name", "County Name", "Month"], as_index=False
        )["Arithmetic Mean"].mean()
        monthly["Year"] = year
        monthly_co.extend(monthly.to_dict("records"))

    geojson = json.loads(COUNTY_SHAPES_FILE.read_text(encoding="utf-8"))
    counties = []
    geoid_by_key = {}
    for feature in geojson["features"]:
        properties = feature["properties"]
        if properties["state"] in EXCLUDED_AREAS:
            continue
        polygon_coordinates = county_outer_rings(feature)
        if not polygon_coordinates:
            continue

        all_x = [x for xs, _ in polygon_coordinates for x in xs]
        all_y = [y for _, ys in polygon_coordinates for y in ys]
        geoid = str(properties["geoid"]).zfill(5)
        key = (
            normalize_name(properties["state"]),
            normalize_name(properties["county"]),
        )
        geoid_by_key[key] = geoid
        matched = metrics_by_year[DEFAULT_YEAR].get(key)
        mean_co = float(matched[0]) if matched is not None else np.nan
        max_co = float(matched[1]) if matched is not None else np.nan
        daily_records = int(matched[2]) if matched is not None else 0

        for xs, ys in polygon_coordinates:
            county = {
                "GEOID": geoid,
                "County": properties["county"],
                "State": properties["state"],
                "Label": f'{properties["county"]}, {properties["state"]}',
                "xs": xs,
                "ys": ys,
                "MeanCO": mean_co,
                "MaxCO": max_co,
                "DailyRecords": daily_records,
                "Status": "Monitored" if matched is not None else "No matched reading",
                "MeanText": f"{mean_co:.3f} ppm" if matched is not None else "No matched reading",
                "MaxText": f"{max_co:.3f} ppm" if matched is not None else "—",
                "min_x": min(all_x),
                "max_x": max(all_x),
                "min_y": min(all_y),
                "max_y": max(all_y),
            }
            population = population_by_geoid.get(geoid, {})
            for population_year, value in population.items():
                county[f"Population_{population_year}"] = value
                county[f"PopulationText_{population_year}"] = (
                    f"{value:,.0f}" if np.isfinite(value) else "No estimate available"
                )
            county["Population"] = county.get(f"Population_{DEFAULT_YEAR}", np.nan)
            county["PopulationText"] = county.get(
                f"PopulationText_{DEFAULT_YEAR}", "No estimate available"
            )
            for year in data_years:
                year_metrics = metrics_by_year[year].get(key)
                year_mean = float(year_metrics[0]) if year_metrics is not None else np.nan
                year_max = float(year_metrics[1]) if year_metrics is not None else np.nan
                year_records = int(year_metrics[2]) if year_metrics is not None else 0
                county[f"MeanCO_{year}"] = year_mean
                county[f"MaxCO_{year}"] = year_max
                county[f"DailyRecords_{year}"] = year_records
                county[f"MeanText_{year}"] = (
                    f"{year_mean:.3f} ppm" if year_metrics is not None else "No matched reading"
                )
                county[f"MaxText_{year}"] = (
                    f"{year_max:.3f} ppm" if year_metrics is not None else "—"
                )
                county[f"Status_{year}"] = (
                    "Monitored" if year_metrics is not None else "No matched reading"
                )
            counties.append(county)

    monthly_co_data = pd.DataFrame(monthly_co)
    monthly_co_data["GEOID"] = monthly_co_data.apply(
        lambda row: geoid_by_key.get(
            (normalize_name(row["State Name"]), normalize_name(row["County Name"]))
        ),
        axis=1,
    )
    monthly_co_data = monthly_co_data.dropna(subset=["GEOID"])
    monthly_co_data = monthly_co_data.rename(
        columns={"Month": "month", "Year": "year", "Arithmetic Mean": "CO"}
    )
    return pd.DataFrame(counties), monthly_co_data


def load_population_data():
    census = pd.read_csv(CENSUS_FILE, dtype={"fips": str})
    population_years = [
        column for column in census.columns if re.fullmatch(r"\d{4}", str(column))
    ]
    census["GEOID"] = census["fips"].str.zfill(5)
    population_by_geoid = {}
    for row in census[["GEOID", *population_years]].to_dict("records"):
        population_by_geoid[row["GEOID"]] = {
            year: pd.to_numeric(row[year], errors="coerce")
            for year in population_years
        }
    return population_years, population_by_geoid


def load_monthly_weather(counties, data_years):
    weather = pd.read_csv(WEATHER_FILE, dtype={"fips": str})
    weather["GEOID"] = weather["fips"].str.zfill(5)
    weather["year"] = pd.to_numeric(weather["year"], errors="coerce")
    weather["month"] = pd.to_numeric(weather["month"], errors="coerce")
    weather = weather[
        weather["GEOID"].isin(counties["GEOID"].unique())
        & weather["year"].between(min(data_years), max(data_years))
    ]
    return weather[["GEOID", "year", "month", "avg_temp", "precip"]]


def build_comparison_data(counties, monthly_co, monthly_weather, population_years, data_years):
    unique_counties = counties.drop_duplicates("GEOID")
    comparison_years = sorted(
        set(data_years) | {int(year) for year in population_years}
    )
    annual_rows = []
    for county in unique_counties.to_dict("records"):
        for year in comparison_years:
            annual_rows.append(
                {
                    "Level": "County",
                    "Place": county["GEOID"],
                    "State": county["State"],
                    "year": year,
                    "CO": county.get(f"MeanCO_{year}", np.nan),
                    "population": county.get(f"Population_{year}", np.nan),
                }
            )

    for state, state_counties in unique_counties.groupby("State"):
        for year in comparison_years:
            co_values = (
                state_counties[f"MeanCO_{year}"].dropna()
                if year in data_years
                else pd.Series(dtype=float)
            )
            population_values = (
                state_counties[f"Population_{year}"].dropna()
                if str(year) in population_years
                else pd.Series(dtype=float)
            )
            annual_rows.append(
                {
                    "Level": "State",
                    "Place": state,
                    "State": state,
                    "year": year,
                    "CO": co_values.mean() if not co_values.empty else np.nan,
                    "population": (
                        population_values.sum() if not population_values.empty else np.nan
                    ),
                }
            )

    county_labels = unique_counties[["GEOID", "State"]].drop_duplicates("GEOID")
    county_monthly = monthly_co.merge(
        monthly_weather,
        on=["GEOID", "year", "month"],
        how="outer",
    ).merge(county_labels, on="GEOID", how="left")
    county_monthly["Level"] = "County"
    county_monthly["Place"] = county_monthly["GEOID"]
    state_monthly = (
        county_monthly.groupby(["State", "year", "month"], as_index=False)[
            ["CO", "avg_temp", "precip"]
        ]
        .mean()
        .rename(columns={"State": "Place"})
    )
    state_monthly["Level"] = "State"
    comparison_monthly = pd.concat(
        [
            county_monthly[
                ["Level", "Place", "year", "month", "CO", "avg_temp", "precip"]
            ],
            state_monthly[
                ["Level", "Place", "year", "month", "CO", "avg_temp", "precip"]
            ],
        ],
        ignore_index=True,
    )
    return pd.DataFrame(annual_rows), comparison_monthly


def load_site_year_data():
    site_years = pd.read_csv(
        SITE_YEAR_FILE,
        usecols=[
            "site_id",
            "year",
            "co_mean",
            "days",
            "complete_annual75",
            "state",
        ],
        dtype={"site_id": str},
    )
    return site_years.dropna(subset=["site_id", "year"]).copy()


def build_state_trends(site_years, available_states):
    complete = site_years[
        site_years["year"].between(FIRST_TREND_YEAR, LAST_TREND_YEAR)
        & site_years["complete_annual75"].fillna(False)
        & site_years["co_mean"].notna()
        & site_years["days"].gt(0)
        & site_years["state"].isin(available_states)
    ].copy()
    complete["weighted_mean"] = complete["co_mean"] * complete["days"]

    def summarize(group_columns):
        summary = complete.groupby(group_columns, as_index=False).agg(
            weighted_mean=("weighted_mean", "sum"),
            days=("days", "sum"),
            sites=("site_id", "nunique"),
        )
        summary["MeanCO"] = summary["weighted_mean"] / summary["days"]
        return summary

    state_trends = summarize(["state", "year"]).rename(columns={"state": "State"})
    national_trend = summarize(["year"])
    national_trend["State"] = "All states"
    return pd.concat(
        [
            national_trend[["State", "year", "MeanCO", "sites", "days"]],
            state_trends[["State", "year", "MeanCO", "sites", "days"]],
        ],
        ignore_index=True,
    )


def build_trend_series(trends, state):
    rows = trends.loc[trends["State"] == state].set_index("year")
    years = list(range(FIRST_TREND_YEAR, LAST_TREND_YEAR + 1))
    means = [
        float(rows.at[year, "MeanCO"]) if year in rows.index else np.nan
        for year in years
    ]
    sites = [int(rows.at[year, "sites"]) if year in rows.index else 0 for year in years]
    return {
        "year": years,
        "mean": means,
        "mean_text": [
            f"{value:.3f} ppm" if np.isfinite(value) else "No data"
            for value in means
        ],
        "sites": sites,
    }


def build_state_outlines(counties):
    outlines = {}
    for state in counties["State"].drop_duplicates():
        edges = {}
        state_rows = counties.loc[counties["State"] == state, ["xs", "ys"]]
        for xs, ys in state_rows.itertuples(index=False, name=None):
            points = list(zip(xs, ys))
            for start, end in zip(points, points[1:]):
                edge = tuple(sorted((start, end)))
                edges[edge] = edges.get(edge, 0) + 1

        boundary = [edge for edge, count in edges.items() if count == 1]
        outlines[state] = {
            "xs": [[start[0], end[0]] for start, end in boundary],
            "ys": [[start[1], end[1]] for start, end in boundary],
        }
    return outlines


def build_dashboard():
    data_years = available_data_years()
    if not data_years:
        raise FileNotFoundError(f"No annual county datasets found in {DATA_DIR}.")
    if DEFAULT_YEAR not in data_years:
        raise FileNotFoundError(
            f"Default dashboard year {DEFAULT_YEAR} is missing from {DATA_DIR}."
        )
    if data_years != list(range(data_years[0], data_years[-1] + 1)):
        raise ValueError("Annual county datasets must be available for consecutive years.")

    population_years, population_by_geoid = load_population_data()
    counties, monthly_co = load_counties(data_years, population_by_geoid)
    monthly_weather = load_monthly_weather(counties, data_years)
    comparison_annual, comparison_monthly = build_comparison_data(
        counties,
        monthly_co,
        monthly_weather,
        population_years,
        data_years,
    )
    site_years = load_site_year_data()
    available_states = set(counties["State"])
    state_trends = build_state_trends(site_years, available_states)
    if state_trends.empty:
        raise ValueError("No complete annual site data matched the county states.")
    state_outlines = build_state_outlines(counties)

    monitored = counties["MeanCO"].dropna()
    if monitored.empty:
        raise ValueError("No 2025 CO readings matched the county boundary data.")

    low = 0.0  # CO concentrations start at zero; tiny negative readings are instrument noise
    high = float(monitored.max())
    if high <= low:
        high = low + 1e-9
    mapper = LinearColorMapper(
        palette=Viridis256,
        low=low,
        high=high,
        nan_color="#bdbdbd",
    )

    all_source = ColumnDataSource(counties)
    source = ColumnDataSource(counties.copy())
    monthly_co_source = ColumnDataSource(monthly_co)
    monthly_weather_source = ColumnDataSource(monthly_weather)
    comparison_annual_source = ColumnDataSource(comparison_annual)
    comparison_monthly_source = ColumnDataSource(comparison_monthly)
    population_chart_source = ColumnDataSource(
        data={"year": [], "population": [], "population_text": []}
    )
    monthly_chart_source = ColumnDataSource(
        data={
            "month": [],
            "co": [],
            "co_text": [],
            "avg_temp": [],
            "temperature_text": [],
            "precip": [],
            "precip_text": [],
        }
    )
    county_summary = counties.drop_duplicates("GEOID")[
        ["GEOID", "County", "State", "Label", "MeanCO", "MeanText"]
    ]
    outline_source = ColumnDataSource(data={"xs": [], "ys": []})
    zoom_state = ColumnDataSource(data={"token": [0]})
    search_target = ColumnDataSource(data={"GEOID": [""]})
    reset_signal = ColumnDataSource(data={"token": [0]})
    trend_data_source = ColumnDataSource(state_trends)
    trend_source = ColumnDataSource(build_trend_series(state_trends, "All states"))
    trend_summary = Div(
        text="<p>Day-weighted average across monitoring site-years with at least 75% annual completeness; the dashed line marks the selected year when available.</p>",
        sizing_mode="stretch_width",
        styles=TEXT_STYLE,
    )
    initial_counties = county_summary.dropna(subset=["MeanCO"]).nlargest(10, "MeanCO")
    county_bar_source = ColumnDataSource(
        data={
            "GEOID": initial_counties["GEOID"].tolist(),
            "county": initial_counties["Label"].tolist(),
            "State": initial_counties["State"].tolist(),
            "MeanCO": initial_counties["MeanCO"].tolist(),
            "MeanText": initial_counties["MeanText"].tolist(),
            "bar_color": ["#4c78a8"] * len(initial_counties),
        }
    )
    county_summary_text = Div(
        text=f"<p>Highest county mean readings in {DEFAULT_YEAR}; the selected county is highlighted.</p>",
        sizing_mode="stretch_width",
        styles=TEXT_STYLE,
    )
    year_slider = Slider(
        title="Select one year",
        start=data_years[0],
        end=data_years[-1],
        value=DEFAULT_YEAR,
        step=1,
        width=320,
        bar_color="#d3dde6",
        stylesheets=[WIDGET_CSS],
    )
    state_options = [("", "Select a state")] + [
        (state, state) for state in sorted(available_states)
    ]
    state_select = Select(
        title="State",
        value="",
        options=state_options,
        width=220,
        stylesheets=[WIDGET_CSS],
    )
    reset_map_button = Button(
        label="Reset map",
        width=120,
        button_type="primary",
        styles={"transform": "translateY(19px)"},
        stylesheets=[WIDGET_CSS],
    )
    county_search = AutocompleteInput(
        title="County",
        value="",
        completions=counties["Label"].drop_duplicates().tolist(),
        min_characters=0,
        case_sensitive=False,
        search_strategy="includes",
        max_completions=50,
        max_height=240,
        width=360,
        placeholder="Choose or search all counties",
        stylesheets=[WIDGET_CSS],
    )
    comparison_counties = (
        counties.drop_duplicates("GEOID")
        .sort_values("Label")
        .drop_duplicates("GEOID")
    )
    annual_coverage = comparison_annual.groupby(
        ["Level", "Place"], as_index=False
    ).agg(
        co_count=("CO", "count"),
        population_count=("population", "count"),
    )
    monthly_coverage = comparison_monthly.groupby(
        ["Level", "Place"], as_index=False
    ).agg(
        co_count=("CO", "count"),
        temperature_count=("avg_temp", "count"),
        precipitation_count=("precip", "count"),
    )
    comparison_coverage = annual_coverage.merge(
        monthly_coverage,
        on=["Level", "Place"],
        suffixes=("_annual", "_monthly"),
    )
    comparison_coverage = comparison_coverage.loc[
        comparison_coverage["co_count_annual"].gt(0)
        & comparison_coverage["population_count"].gt(0)
        & comparison_coverage["co_count_monthly"].gt(0)
        & comparison_coverage["temperature_count"].gt(0)
        & comparison_coverage["precipitation_count"].gt(0)
    ]
    covered_counties = set(
        comparison_coverage.loc[
            comparison_coverage["Level"] == "County", "Place"
        ]
    )
    covered_states = set(
        comparison_coverage.loc[
            comparison_coverage["Level"] == "State", "Place"
        ]
    )
    comparison_county_options = [
        (row.GEOID, row.Label)
        for row in comparison_counties[["Label", "GEOID"]].itertuples(index=False)
        if row.GEOID in covered_counties
    ]
    comparison_state_options = [
        (state, state) for state in sorted(covered_states)
    ]
    if not comparison_county_options:
        raise ValueError("No counties have data for all comparison metrics.")
    if not comparison_state_options:
        raise ValueError("No states have data for all comparison metrics.")
    second_county_index = min(1, len(comparison_county_options) - 1)
    comparison_level = Select(
        title="Compare",
        value="County",
        options=["County", "State"],
        width=150,
        stylesheets=[WIDGET_CSS],
    )
    comparison_place_a = Select(
        title=comparison_county_options[0][1],
        value=comparison_county_options[0][0],
        options=comparison_county_options,
        width=280,
        stylesheets=[WIDGET_CSS],
    )
    comparison_place_b = Select(
        title=comparison_county_options[second_county_index][1],
        value=comparison_county_options[second_county_index][0],
        options=comparison_county_options,
        width=280,
        stylesheets=[WIDGET_CSS],
    )
    comparison_year = Select(
        title="Monthly data year",
        value=str(DEFAULT_YEAR),
        options=[str(year) for year in data_years],
        width=160,
        stylesheets=[WIDGET_CSS],
    )
    initial_comparison_places = [
        comparison_county_options[0][0],
        comparison_county_options[second_county_index][0],
    ]
    comparison_co_source_a = ColumnDataSource(data={"year": [], "value": []})
    comparison_co_source_b = ColumnDataSource(data={"year": [], "value": []})
    comparison_monthly_source_a = ColumnDataSource(
        data={
            "month": [],
            "co": [],
            "avg_temp": [],
            "precip": [],
        }
    )
    comparison_monthly_source_b = ColumnDataSource(
        data={
            "month": [],
            "co": [],
            "avg_temp": [],
            "precip": [],
        }
    )

    def initial_annual_series(place, metric):
        selected = comparison_annual.loc[
            (comparison_annual["Level"] == "County")
            & (comparison_annual["Place"] == place),
            ["year", metric],
        ]
        return {
            "year": selected["year"].tolist(),
            "value": selected[metric].tolist(),
        }

    def initial_monthly_series(place):
        selected = comparison_monthly.loc[
            (comparison_monthly["Level"] == "County")
            & (comparison_monthly["Place"] == place)
            & (comparison_monthly["year"] == DEFAULT_YEAR)
        ].set_index("month")
        return {
            "month": list(range(1, 13)),
            "co": [selected["CO"].get(month, np.nan) for month in range(1, 13)],
            "avg_temp": [
                selected["avg_temp"].get(month, np.nan) for month in range(1, 13)
            ],
            "precip": [
                selected["precip"].get(month, np.nan) for month in range(1, 13)
            ],
        }

    for place, co_source, monthly_source in [
        (
            initial_comparison_places[0],
            comparison_co_source_a,
            comparison_monthly_source_a,
        ),
        (
            initial_comparison_places[1],
            comparison_co_source_b,
            comparison_monthly_source_b,
        ),
    ]:
        co_source.data = initial_annual_series(place, "CO")
        monthly_source.data = initial_monthly_series(place)
    county_card = Div(
        text="<h2>County details</h2><p>Select or search for a county to see its population, CO, and weather.</p>",
        width=260,
        sizing_mode="stretch_height",
        styles=TEXT_STYLE,
    )
    map_note = Div(
        text=(
            "<p>The slider selects one calendar year at a time; data from earlier years is not accumulated. "
            "Each county is colored by its average carbon monoxide (CO) for that year, in ppm. "
            "<strong>Gray counties have no monitor</strong>: that means no data, not zero CO.</p>"
        ),
        sizing_mode="stretch_width",
        styles={**TEXT_STYLE, "color": MUTED_COLOR},
    )
    # Start (and reset to) a view of the lower 48 states. Alaska, Hawaii, and
    # Puerto Rico are still on the map: pan, zoom, or pick them in the State menu.
    full_bounds = lower48_view()

    plot = figure(
        title=f"Average carbon monoxide by county ({DEFAULT_YEAR})",
        x_range=Range1d(
            full_bounds["min_x"],
            full_bounds["max_x"],
        ),
        y_range=Range1d(
            full_bounds["min_y"],
            full_bounds["max_y"],
        ),
        x_axis_type="mercator",
        y_axis_type="mercator",
        height=650,
        sizing_mode="stretch_width",
        tools=["pan", "wheel_zoom", "reset", "save"],
        active_scroll="wheel_zoom",
        toolbar_location="below",
    )
    plot.add_tile(
        WMTSTileSource(
            url="https://tile.openstreetmap.de/{Z}/{X}/{Y}.png",
            attribution="&copy; OpenStreetMap contributors",
        )
    )
    counties_renderer = plot.patches(
        xs="xs",
        ys="ys",
        source=source,
        fill_color=transform("MeanCO", mapper),
        fill_alpha=0.85,
        line_color="#ffffff",
        line_width=0.35,
    )
    plot.multi_line(
        xs="xs",
        ys="ys",
        source=outline_source,
        line_color="#2b6cb0",
        line_width=2.5,
    )
    plot.add_tools(
        HoverTool(
            renderers=[counties_renderer],
            tooltips=[
                ("County", "@County"),
                ("State", "@State"),
                ("Status", "@Status"),
                ("Annual mean", "@MeanText"),
                ("Annual maximum", "@MaxText"),
                ("Daily records", "@DailyRecords{0,0}"),
                ("Population estimate", "@PopulationText"),
            ],
        )
    )
    color_bar = ColorBar(
        color_mapper=mapper,
        title=f"Annual mean ({DEFAULT_YEAR}, ppm)",
        title_text_font=FONT,
        title_text_color=MUTED_COLOR,
        title_text_font_style="normal",
        major_label_text_font=FONT,
        major_label_text_color=MUTED_COLOR,
    )
    plot.add_layout(color_bar, "right")
    style_plot(plot)
    plot.axis.visible = False
    plot.grid.visible = False

    tap_tool = TapTool(renderers=[counties_renderer])
    plot.add_tools(tap_tool)
    plot.toolbar.active_tap = tap_tool

    trend_max = float(state_trends["MeanCO"].max())
    trend_plot = figure(
        title="CO trend - All states",
        x_range=Range1d(FIRST_TREND_YEAR - 0.5, LAST_TREND_YEAR + 0.5),
        y_range=Range1d(0, max(trend_max * 1.1, 0.01)),
        height=340,
        sizing_mode="stretch_width",
        tools=["pan", "wheel_zoom", "reset", "save"],
        active_scroll="wheel_zoom",
        toolbar_location="below",
    )
    trend_plot.line(
        x="year",
        y="mean",
        source=trend_source,
        line_width=2,
        color="#4c78a8",
    )
    trend_points = trend_plot.scatter(
        x="year",
        y="mean",
        source=trend_source,
        size=8,
        color="#4c78a8",
    )
    trend_plot.xaxis.axis_label = "Year"
    trend_plot.yaxis.axis_label = "Annual mean CO (ppm)"
    style_plot(trend_plot)
    trend_plot.add_tools(
        HoverTool(
            renderers=[trend_points],
            tooltips=[
                ("Year", "@year"),
                ("Annual mean", "@mean_text"),
                ("Monitoring sites", "@sites"),
            ],
        )
    )
    year_marker = Span(
        location=DEFAULT_YEAR,
        dimension="height",
        line_color="#f28e2b",
        line_dash="dashed",
        line_width=2,
    )
    trend_plot.add_layout(year_marker)

    # Horizontal bars so county names read left to right; highest county on top
    # (categorical factors are listed bottom-to-top, hence the reversal).
    county_plot = figure(
        title=f"Top counties - All states ({DEFAULT_YEAR})",
        y_range=initial_counties["Label"].tolist()[::-1],
        x_range=Range1d(
            0,
            max(float(initial_counties["MeanCO"].max()) * 1.1, 0.01),
        ),
        height=340,
        sizing_mode="stretch_width",
        tools="",
    )
    county_bars = county_plot.hbar(
        y="county",
        right="MeanCO",
        height=0.7,
        source=county_bar_source,
        color="bar_color",
    )
    county_plot.xaxis.axis_label = "Annual mean CO (ppm)"
    county_plot.ygrid.grid_line_color = None
    style_plot(county_plot)
    county_plot.add_tools(
        HoverTool(
            renderers=[county_bars],
            tooltips=[
                ("County", "@county"),
                ("State", "@State"),
                ("Annual mean", "@MeanText"),
            ],
        )
    )

    population_plot = figure(
        title="County population (select a county)",
        x_range=Range1d(
            min(int(year) for year in population_years),
            max(int(year) for year in population_years),
        ),
        height=250,
        sizing_mode="stretch_width",
        tools="pan,wheel_zoom,reset,save",
        active_scroll="wheel_zoom",
        toolbar_location="below",
    )
    population_plot.line(
        x="year",
        y="population",
        source=population_chart_source,
        line_width=2,
        color="#59a14f",
    )
    population_points = population_plot.scatter(
        x="year",
        y="population",
        source=population_chart_source,
        size=7,
        color="#59a14f",
    )
    population_plot.xaxis.axis_label = "Year"
    population_plot.yaxis.axis_label = "Population"
    style_plot(population_plot)
    population_plot.add_tools(
        HoverTool(
            renderers=[population_points],
            tooltips=[("Year", "@year"), ("Population", "@population_text")],
        )
    )
    population_year_marker = Span(
        location=DEFAULT_YEAR,
        dimension="height",
        line_color="#f28e2b",
        line_dash="dashed",
        line_width=2,
    )
    population_plot.add_layout(population_year_marker)

    month_range = Range1d(0.5, 12.5)
    month_labels = {
        1: "Jan",
        2: "Feb",
        3: "Mar",
        4: "Apr",
        5: "May",
        6: "Jun",
        7: "Jul",
        8: "Aug",
        9: "Sep",
        10: "Oct",
        11: "Nov",
        12: "Dec",
    }
    monthly_co_plot = figure(
        title="Monthly county CO (select a county)",
        x_range=month_range,
        height=230,
        sizing_mode="stretch_width",
        tools="pan,wheel_zoom,reset,save",
        active_scroll="wheel_zoom",
        toolbar_location="below",
    )
    monthly_co_plot.line(
        x="month",
        y="co",
        source=monthly_chart_source,
        line_width=2,
        color="#4c78a8",
    )
    monthly_co_points = monthly_co_plot.scatter(
        x="month",
        y="co",
        source=monthly_chart_source,
        size=7,
        color="#4c78a8",
    )
    monthly_co_plot.xaxis.axis_label = "Month"
    monthly_co_plot.xaxis.ticker = list(month_labels)
    monthly_co_plot.xaxis.major_label_overrides = month_labels
    monthly_co_plot.yaxis.axis_label = "Mean CO (ppm)"
    style_plot(monthly_co_plot)
    monthly_co_plot.add_tools(
        HoverTool(
            renderers=[monthly_co_points],
            tooltips=[("Month", "@month"), ("Mean CO", "@co_text")],
        )
    )

    temperature_plot = figure(
        title="Monthly average temperature (select a county)",
        x_range=month_range,
        height=210,
        sizing_mode="stretch_width",
        tools="pan,wheel_zoom,reset,save",
        active_scroll="wheel_zoom",
        toolbar_location="below",
    )
    temperature_points = temperature_plot.scatter(
        x="month",
        y="avg_temp",
        source=monthly_chart_source,
        size=7,
        color="#e15759",
    )
    temperature_plot.line(
        x="month",
        y="avg_temp",
        source=monthly_chart_source,
        line_width=2,
        color="#e15759",
    )
    temperature_plot.xaxis.axis_label = "Month"
    temperature_plot.xaxis.ticker = list(month_labels)
    temperature_plot.xaxis.major_label_overrides = month_labels
    temperature_plot.yaxis.axis_label = "Average temperature (°F)"
    style_plot(temperature_plot)
    temperature_plot.add_tools(
        HoverTool(
            renderers=[temperature_points],
            tooltips=[("Month", "@month"), ("Average temperature", "@temperature_text")],
        )
    )

    precipitation_plot = figure(
        title="Monthly precipitation (select a county)",
        x_range=month_range,
        height=210,
        sizing_mode="stretch_width",
        tools="pan,wheel_zoom,reset,save",
        active_scroll="wheel_zoom",
        toolbar_location="below",
    )
    precipitation_bars = precipitation_plot.vbar(
        x="month",
        top="precip",
        width=0.7,
        source=monthly_chart_source,
        color="#76b7b2",
    )
    precipitation_plot.xaxis.axis_label = "Month"
    precipitation_plot.xaxis.ticker = list(month_labels)
    precipitation_plot.xaxis.major_label_overrides = month_labels
    precipitation_plot.yaxis.axis_label = "Precipitation (in)"
    style_plot(precipitation_plot)
    precipitation_plot.add_tools(
        HoverTool(
            renderers=[precipitation_bars],
            tooltips=[("Month", "@month"), ("Precipitation", "@precip_text")],
        )
    )

    initial_comparison_labels = [
        comparison_county_options[0][1],
        comparison_county_options[second_county_index][1],
    ]

    def initial_population_details(place):
        population_rows = comparison_annual.loc[
            (comparison_annual["Level"] == "County")
            & (comparison_annual["Place"] == place)
            & comparison_annual["population"].notna()
        ].sort_values("year")
        rows_before_selected_year = population_rows.loc[
            population_rows["year"] <= DEFAULT_YEAR
        ]
        selected_row = (
            rows_before_selected_year.iloc[-1]
            if not rows_before_selected_year.empty
            else population_rows.iloc[-1]
        )
        return (
            selected_row["State"],
            int(selected_row["year"]),
            float(selected_row["population"]),
        )

    def initial_population_card(label, place):
        state, population_year, population = initial_population_details(place)
        return (
            f"<h3>{label}</h3>"
            f"<p><strong>State:</strong> {state}</p>"
            f"<p><strong>Population:</strong> {population:,.0f} "
            f"({population_year} estimate)</p>"
        )

    comparison_population_summary = Div(
        text=(
            initial_population_card(
                initial_comparison_labels[0], initial_comparison_places[0]
            )
            + "<hr>"
            + initial_population_card(
                initial_comparison_labels[1], initial_comparison_places[1]
            )
        ),
        width=320,
        height=300,
        sizing_mode="stretch_height",
        styles={
            **TEXT_STYLE,
            "background-color": "#f5f8fa",
            "border-radius": "6px",
            "padding": "12px",
        },
    )

    comparison_co_plot = figure(
        title=f"Annual CO: {initial_comparison_labels[0]} vs {initial_comparison_labels[1]}",
        x_range=Range1d(data_years[0] - 0.5, data_years[-1] + 0.5),
        y_range=Range1d(
            0,
            max(float(comparison_annual["CO"].max()) * 1.1, 0.01),
        ),
        height=300,
        sizing_mode="stretch_width",
        tools="pan,wheel_zoom,reset,save",
        active_scroll="wheel_zoom",
        toolbar_location="below",
    )
    comparison_co_a = comparison_co_plot.line(
        x="year",
        y="value",
        source=comparison_co_source_a,
        line_width=2,
        color="#4c78a8",
        legend_label=initial_comparison_labels[0],
    )
    comparison_co_b = comparison_co_plot.line(
        x="year",
        y="value",
        source=comparison_co_source_b,
        line_width=2,
        color="#f28e2b",
        legend_label=initial_comparison_labels[1],
    )
    comparison_co_plot.xaxis.axis_label = "Year"
    comparison_co_plot.yaxis.axis_label = "Annual mean CO (ppm)"
    comparison_co_plot.legend.location = "top_left"
    style_plot(comparison_co_plot)
    comparison_co_plot.add_tools(
        HoverTool(
            renderers=[comparison_co_a, comparison_co_b],
            tooltips=[("Year", "@year"), ("Annual mean CO", "@value{0.000} ppm")],
        )
    )

    comparison_month_range = Range1d(0.5, 12.5)
    comparison_monthly_co_plot = figure(
        title=f"Monthly CO ({DEFAULT_YEAR})",
        x_range=comparison_month_range,
        height=260,
        sizing_mode="stretch_width",
        tools="pan,wheel_zoom,reset,save",
        active_scroll="wheel_zoom",
        toolbar_location="below",
    )
    comparison_monthly_co_a = comparison_monthly_co_plot.line(
        x="month",
        y="co",
        source=comparison_monthly_source_a,
        line_width=2,
        color="#4c78a8",
        legend_label=initial_comparison_labels[0],
    )
    comparison_monthly_co_b = comparison_monthly_co_plot.line(
        x="month",
        y="co",
        source=comparison_monthly_source_b,
        line_width=2,
        color="#f28e2b",
        legend_label=initial_comparison_labels[1],
    )
    comparison_monthly_co_plot.xaxis.axis_label = "Month"
    comparison_monthly_co_plot.xaxis.ticker = list(month_labels)
    comparison_monthly_co_plot.xaxis.major_label_overrides = month_labels
    comparison_monthly_co_plot.yaxis.axis_label = "Mean CO (ppm)"
    comparison_monthly_co_plot.legend.location = "top_left"
    style_plot(comparison_monthly_co_plot)
    comparison_monthly_co_plot.add_tools(
        HoverTool(
            renderers=[comparison_monthly_co_a, comparison_monthly_co_b],
            tooltips=[("Month", "@month"), ("Mean CO", "@co{0.000} ppm")],
        )
    )

    comparison_temperature_plot = figure(
        title=f"Monthly average temperature ({DEFAULT_YEAR})",
        x_range=comparison_month_range,
        height=260,
        sizing_mode="stretch_width",
        tools="pan,wheel_zoom,reset,save",
        active_scroll="wheel_zoom",
        toolbar_location="below",
    )
    comparison_temperature_a = comparison_temperature_plot.line(
        x="month",
        y="avg_temp",
        source=comparison_monthly_source_a,
        line_width=2,
        color="#4c78a8",
        legend_label=initial_comparison_labels[0],
    )
    comparison_temperature_b = comparison_temperature_plot.line(
        x="month",
        y="avg_temp",
        source=comparison_monthly_source_b,
        line_width=2,
        color="#f28e2b",
        legend_label=initial_comparison_labels[1],
    )
    comparison_temperature_plot.xaxis.axis_label = "Month"
    comparison_temperature_plot.xaxis.ticker = list(month_labels)
    comparison_temperature_plot.xaxis.major_label_overrides = month_labels
    comparison_temperature_plot.yaxis.axis_label = "Average temperature (°F)"
    comparison_temperature_plot.legend.location = "top_left"
    style_plot(comparison_temperature_plot)
    comparison_temperature_plot.add_tools(
        HoverTool(
            renderers=[comparison_temperature_a, comparison_temperature_b],
            tooltips=[
                ("Month", "@month"),
                ("Average temperature", "@avg_temp{0.0} °F"),
            ],
        )
    )

    comparison_precipitation_plot = figure(
        title=f"Monthly precipitation ({DEFAULT_YEAR})",
        x_range=comparison_month_range,
        height=260,
        sizing_mode="stretch_width",
        tools="pan,wheel_zoom,reset,save",
        active_scroll="wheel_zoom",
        toolbar_location="below",
    )
    comparison_precipitation_a = comparison_precipitation_plot.line(
        x="month",
        y="precip",
        source=comparison_monthly_source_a,
        line_width=2,
        color="#4c78a8",
        legend_label=initial_comparison_labels[0],
    )
    comparison_precipitation_b = comparison_precipitation_plot.line(
        x="month",
        y="precip",
        source=comparison_monthly_source_b,
        line_width=2,
        color="#f28e2b",
        legend_label=initial_comparison_labels[1],
    )
    comparison_precipitation_plot.xaxis.axis_label = "Month"
    comparison_precipitation_plot.xaxis.ticker = list(month_labels)
    comparison_precipitation_plot.xaxis.major_label_overrides = month_labels
    comparison_precipitation_plot.yaxis.axis_label = "Precipitation (in)"
    comparison_precipitation_plot.legend.location = "top_left"
    style_plot(comparison_precipitation_plot)
    comparison_precipitation_plot.add_tools(
        HoverTool(
            renderers=[comparison_precipitation_a, comparison_precipitation_b],
            tooltips=[("Month", "@month"), ("Precipitation", "@precip{0.00} in")],
        )
    )

    comparison_update = CustomJS(
        args={
            "comparison_level": comparison_level,
            "comparison_place_a": comparison_place_a,
            "comparison_place_b": comparison_place_b,
            "comparison_year": comparison_year,
            "comparison_annual_source": comparison_annual_source,
            "comparison_monthly_source": comparison_monthly_source,
            "comparison_co_source_a": comparison_co_source_a,
            "comparison_co_source_b": comparison_co_source_b,
            "comparison_monthly_source_a": comparison_monthly_source_a,
            "comparison_monthly_source_b": comparison_monthly_source_b,
            "comparison_co_plot": comparison_co_plot,
            "comparison_population_summary": comparison_population_summary,
            "comparison_monthly_co_plot": comparison_monthly_co_plot,
            "comparison_temperature_plot": comparison_temperature_plot,
            "comparison_precipitation_plot": comparison_precipitation_plot,
        },
        code=f"""
            const countyOptions = {json.dumps(comparison_county_options)};
            const stateOptions = {json.dumps(comparison_state_options)};
            if (cb_obj === comparison_level) {{
                const options = comparison_level.value === "County"
                    ? countyOptions
                    : stateOptions;
                comparison_place_a.options = options;
                comparison_place_b.options = options;
                comparison_place_a.value = options[0][0];
                comparison_place_b.value = options[Math.min(1, options.length - 1)][0];
            }}

            const level = comparison_level.value;
            const placeA = comparison_place_a.value;
            const placeB = comparison_place_b.value;
            const year = Number(comparison_year.value);
            const annual = comparison_annual_source.data;
            const labels = new Map(
                (level === "County" ? countyOptions : stateOptions)
                    .map(([value, label]) => [value, label])
            );
            const annualSeries = (place, metric) => {{
                const series = {{year: [], value: []}};
                for (let i = 0; i < annual.year.length; i++) {{
                    if (annual.Level[i] !== level || annual.Place[i] !== place) continue;
                    series.year.push(annual.year[i]);
                    series.value.push(annual[metric][i]);
                }}
                return series;
            }};
            comparison_co_source_a.data = annualSeries(placeA, "CO");
            comparison_co_source_b.data = annualSeries(placeB, "CO");

            const monthlyData = comparison_monthly_source.data;
            const monthlySeries = (place) => {{
                const series = {{
                    month: Array.from({{length: 12}}, (_, i) => i + 1),
                    co: Array(12).fill(NaN),
                    avg_temp: Array(12).fill(NaN),
                    precip: Array(12).fill(NaN),
                }};
                for (let i = 0; i < monthlyData.month.length; i++) {{
                    if (monthlyData.Level[i] !== level
                        || monthlyData.Place[i] !== place
                        || Number(monthlyData.year[i]) !== year) continue;
                    const month = Number(monthlyData.month[i]) - 1;
                    series.co[month] = monthlyData.CO[i];
                    series.avg_temp[month] = monthlyData.avg_temp[i];
                    series.precip[month] = monthlyData.precip[i];
                }}
                return series;
            }};
            comparison_monthly_source_a.data = monthlySeries(placeA);
            comparison_monthly_source_b.data = monthlySeries(placeB);

            const labelA = labels.get(placeA);
            const labelB = labels.get(placeB);
            comparison_place_a.title = labelA;
            comparison_place_b.title = labelB;
            const populationDetails = (place) => {{
                let state = "";
                let selected = null;
                let latest = null;
                for (let i = 0; i < annual.year.length; i++) {{
                    if (annual.Level[i] !== level || annual.Place[i] !== place) continue;
                    state = annual.State[i];
                    const population = annual.population[i];
                    if (!Number.isFinite(population)) continue;
                    const candidate = {{
                        year: Number(annual.year[i]),
                        population: population,
                    }};
                    if (latest === null || candidate.year > latest.year) latest = candidate;
                    if (candidate.year <= year
                        && (selected === null || candidate.year > selected.year)) {{
                        selected = candidate;
                    }}
                }}
                return {{state: state, population: selected === null ? latest : selected}};
            }};
            const populationCard = (label, place) => {{
                const details = populationDetails(place);
                const estimate = details.population === null
                    ? "No estimate available"
                    : `${{Math.round(details.population.population).toLocaleString()}} `
                        + `(${{details.population.year}} estimate)`;
                return `<h3>${{label}}</h3>
                    <p><strong>State:</strong> ${{details.state}}</p>
                    <p><strong>Population:</strong> ${{estimate}}</p>`;
            }};
            comparison_population_summary.text =
                populationCard(labelA, placeA)
                + "<hr>"
                + populationCard(labelB, placeB);
            const updateLegendLabels = (plot) => {{
                const legend = plot.legend[0];
                legend.items[0].label = {{value: labelA}};
                legend.items[1].label = {{value: labelB}};
            }};
            updateLegendLabels(comparison_co_plot);
            updateLegendLabels(comparison_monthly_co_plot);
            updateLegendLabels(comparison_temperature_plot);
            updateLegendLabels(comparison_precipitation_plot);
            comparison_co_plot.title.text = `Annual CO: ${{labelA}} vs ${{labelB}}`;
            comparison_monthly_co_plot.title.text =
                `Monthly CO (${{year}}): ${{labelA}} vs ${{labelB}}`;
            comparison_temperature_plot.title.text =
                `Monthly average temperature (${{year}}): ${{labelA}} vs ${{labelB}}`;
            comparison_precipitation_plot.title.text =
                `Monthly precipitation (${{year}}): ${{labelA}} vs ${{labelB}}`;
        """,
    )
    for widget in [
        comparison_level,
        comparison_place_a,
        comparison_place_b,
        comparison_year,
    ]:
        widget.js_on_change("value", comparison_update)

    # County search: listen to both "value" (picked completion / Enter)
    # and "value_input" (typing). Same callback for both.
    search_js = CustomJS(
        args={
            "source": source,
            "all_source": all_source,
            "county_card": county_card,
            "plot": plot,
            "zoom_state": zoom_state,
            "county_search": county_search,
            "state_select": state_select,
            "search_target": search_target,
        },
        code="""
            const data = all_source.data;
            const countyIndex = data.Label.indexOf(county_search.value);
            if (countyIndex < 0) return;
            const geoid = data.GEOID[countyIndex];
            const state = data.State[countyIndex];
            search_target.data = {GEOID: [geoid]};
            if (state_select.value !== state) {
                state_select.value = state;
                return;
            }

            const index = source.data.GEOID.indexOf(geoid);
            if (index < 0) return;

            search_target.data = {GEOID: [""]};
            zoom_state.data = {token: [zoom_state.data.token[0] + 1]};
            source.selected.indices = [index];
            const visibleData = source.data;
            const paddingX = Math.max((visibleData.max_x[index] - visibleData.min_x[index]) * 0.1, 30000);
            const paddingY = Math.max((visibleData.max_y[index] - visibleData.min_y[index]) * 0.1, 30000);
            plot.x_range.start = visibleData.min_x[index] - paddingX;
            plot.x_range.end = visibleData.max_x[index] + paddingX;
            plot.y_range.start = visibleData.min_y[index] - paddingY;
            plot.y_range.end = visibleData.max_y[index] + paddingY;
        """,
    )
    county_search.js_on_change("value", search_js)

    chart_update = CustomJS(
        args={
            "source": source,
            "all_source": all_source,
            "state_select": state_select,
            "year_slider": year_slider,
            "trend_data_source": trend_data_source,
            "trend_source": trend_source,
            "trend_plot": trend_plot,
            "year_marker": year_marker,
            "population_year_marker": population_year_marker,
            "trend_summary": trend_summary,
            "county_bar_source": county_bar_source,
            "county_plot": county_plot,
            "county_summary_text": county_summary_text,
            "county_card": county_card,
            "population_chart_source": population_chart_source,
            "population_plot": population_plot,
            "monthly_co_source": monthly_co_source,
            "monthly_weather_source": monthly_weather_source,
            "monthly_chart_source": monthly_chart_source,
            "monthly_co_plot": monthly_co_plot,
            "temperature_plot": temperature_plot,
            "precipitation_plot": precipitation_plot,
        },
        code=f"""
            const populationYears = {json.dumps(population_years)};
            const selectedIndex = source.selected.indices[0];
            let state = state_select.value || "All states";
            const year = Math.round(year_slider.value);
            let selectedGeoid = null;
            if (selectedIndex !== undefined) {{
                state = source.data.State[selectedIndex];
                selectedGeoid = source.data.GEOID[selectedIndex];
            }}

            const trendData = trend_data_source.data;
            const trendsByYear = new Map();
            for (let i = 0; i < trendData.year.length; i++) {{
                if (trendData.State[i] === state) {{
                    trendsByYear.set(trendData.year[i], i);
                }}
            }}
            const trend = {{year: [], mean: [], mean_text: [], sites: []}};
            for (let y = {FIRST_TREND_YEAR}; y <= {LAST_TREND_YEAR}; y++) {{
                const index = trendsByYear.get(y);
                trend.year.push(y);
                trend.mean.push(index === undefined ? NaN : trendData.MeanCO[index]);
                trend.mean_text.push(index === undefined
                    ? "No qualifying data"
                    : `${{trendData.MeanCO[index].toFixed(3)}} ppm`);
                trend.sites.push(index === undefined ? 0 : trendData.sites[index]);
            }}
            trend_source.data = trend;
            const trendMaximum = Math.max(...trend.mean.filter(Number.isFinite), 0);
            trend_plot.y_range.start = 0;
            trend_plot.y_range.end = Math.max(trendMaximum * 1.1, 0.01);
            year_marker.location = year;
            year_marker.visible = year >= {FIRST_TREND_YEAR} && year <= {LAST_TREND_YEAR};
            population_year_marker.location = year;
            population_year_marker.visible = year >= {min(int(year) for year in population_years)}
                && year <= {max(int(year) for year in population_years)};
            trend_plot.title.text = `CO trend - ${{state}}`;
            trend_summary.text = `<p>Day-weighted average across monitoring site-years with at least 75% annual completeness. Showing ${{state}} from {FIRST_TREND_YEAR} to {LAST_TREND_YEAR}; dashed line marks the selected map year when available.</p>`;

            const countyData = all_source.data;
            const seen = new Set();
            const counties = [];
            const meanField = `MeanCO_${{year}}`;
            const textField = `MeanText_${{year}}`;
            for (let i = 0; i < countyData.GEOID.length; i++) {{
                if (seen.has(countyData.GEOID[i])) continue;
                seen.add(countyData.GEOID[i]);
                if (state !== "All states" && countyData.State[i] !== state) continue;
                if (!Number.isFinite(countyData[meanField][i])) continue;
                counties.push({{
                    GEOID: countyData.GEOID[i],
                    county: countyData.Label[i],
                    State: countyData.State[i],
                    MeanCO: countyData[meanField][i],
                    MeanText: countyData[textField][i],
                }});
            }}
            counties.sort((a, b) => b.MeanCO - a.MeanCO);
            const visible = counties.slice(0, 10);
            if (selectedGeoid !== null && !visible.some((row) => row.GEOID === selectedGeoid)) {{
                const selected = counties.find((row) => row.GEOID === selectedGeoid);
                if (selected !== undefined) visible.push(selected);
            }}
            county_bar_source.data = {{
                GEOID: visible.map((row) => row.GEOID),
                county: visible.map((row) => row.county),
                State: visible.map((row) => row.State),
                MeanCO: visible.map((row) => row.MeanCO),
                MeanText: visible.map((row) => row.MeanText),
                bar_color: visible.map((row) => row.GEOID === selectedGeoid ? "#f28e2b" : "#4c78a8"),
            }};
            county_plot.y_range.factors = visible.map((row) => row.county).reverse();
            const maximum = visible.length ? Math.max(...visible.map((row) => row.MeanCO)) : 0;
            county_plot.x_range.start = 0;
            county_plot.x_range.end = Math.max(maximum * 1.1, 0.01);
            county_plot.title.text = `Top counties - ${{state}} (${{year}})`;
            county_summary_text.text = selectedGeoid === null
                ? `<p>Top 10 county means in ${{state}} for ${{year}}, using the same values shown on the map.</p>`
                : `<p>Top county means in ${{state}} for ${{year}}. The selected county is highlighted.</p>`;

            const population = {{year: [], population: [], population_text: []}};
            if (selectedIndex !== undefined) {{
                for (const populationYear of populationYears) {{
                    const value = source.data[`Population_${{populationYear}}`][selectedIndex];
                    if (!Number.isFinite(value)) continue;
                    population.year.push(Number(populationYear));
                    population.population.push(value);
                    population.population_text.push(
                        source.data[`PopulationText_${{populationYear}}`][selectedIndex]
                    );
                }}
            }}
            population_chart_source.data = population;
            const populationMaximum = Math.max(...population.population, 0);
            population_plot.y_range.start = 0;
            population_plot.y_range.end = Math.max(populationMaximum * 1.1, 1);

            const monthly = {{
                month: [],
                co: [],
                co_text: [],
                avg_temp: [],
                temperature_text: [],
                precip: [],
                precip_text: [],
            }};
            if (selectedGeoid !== null) {{
                for (let month = 1; month <= 12; month++) {{
                    monthly.month.push(month);
                    monthly.co.push(NaN);
                    monthly.co_text.push("No CO data");
                    monthly.avg_temp.push(NaN);
                    monthly.temperature_text.push("No weather data");
                    monthly.precip.push(NaN);
                    monthly.precip_text.push("No weather data");
                }}
                const coData = monthly_co_source.data;
                for (let i = 0; i < coData.GEOID.length; i++) {{
                    if (coData.GEOID[i] !== selectedGeoid || Number(coData.year[i]) !== year) continue;
                    const monthIndex = Number(coData.month[i]) - 1;
                    const value = coData.CO[i];
                    monthly.co[monthIndex] = value;
                    monthly.co_text[monthIndex] = Number.isFinite(value)
                        ? `${{value.toFixed(3)}} ppm`
                        : "No CO data";
                }}
                const weatherData = monthly_weather_source.data;
                for (let i = 0; i < weatherData.GEOID.length; i++) {{
                    if (weatherData.GEOID[i] !== selectedGeoid || Number(weatherData.year[i]) !== year) continue;
                    const monthIndex = Number(weatherData.month[i]) - 1;
                    const temperature = weatherData.avg_temp[i];
                    const precipitation = weatherData.precip[i];
                    monthly.avg_temp[monthIndex] = temperature;
                    monthly.temperature_text[monthIndex] = Number.isFinite(temperature)
                        ? `${{temperature.toFixed(1)}} °F`
                        : "No temperature data";
                    monthly.precip[monthIndex] = precipitation;
                    monthly.precip_text[monthIndex] = Number.isFinite(precipitation)
                        ? `${{precipitation.toFixed(2)}} in`
                        : "No precipitation data";
                }}
            }}
            monthly_chart_source.data = monthly;
            const countyLabel = selectedIndex === undefined
                ? null
                : `${{source.data.County[selectedIndex]}}, ${{source.data.State[selectedIndex]}}`;
            const hasPopulation = population.population.length > 0;
            const hasMonthlyCO = monthly.co.some(Number.isFinite);
            const hasTemperature = monthly.avg_temp.some(Number.isFinite);
            const hasPrecipitation = monthly.precip.some(Number.isFinite);
            population_plot.title.text = countyLabel === null
                ? "County population (select a county)"
                : `Population estimates - ${{countyLabel}}${{hasPopulation ? "" : " (no estimates)"}}`;
            monthly_co_plot.title.text = countyLabel === null
                ? "Monthly county CO (select a county)"
                : `Monthly county CO - ${{countyLabel}} (${{year}})${{hasMonthlyCO ? "" : " (no data)"}}`;
            temperature_plot.title.text = countyLabel === null
                ? "Monthly average temperature (select a county)"
                : `Monthly average temperature - ${{countyLabel}} (${{year}})${{hasTemperature ? "" : " (no data)"}}`;
            precipitation_plot.title.text = countyLabel === null
                ? "Monthly precipitation (select a county)"
                : `Monthly precipitation - ${{countyLabel}} (${{year}})${{hasPrecipitation ? "" : " (no data)"}}`;

            if (selectedIndex === undefined) {{
                county_card.text = state === "All states"
                    ? "<h2>County details</h2><p>Select or search for a county to see its population, CO, and weather.</p>"
                    : `<h2>${{state}}</h2><p>Select or search for a county to see its population, CO, and weather.</p>`;
            }} else {{
                const county = source.data;
                county_card.text = `
                    <h2>${{county.County[selectedIndex]}}, ${{county.State[selectedIndex]}}</h2>
                    <p><strong>Status:</strong> ${{county.Status[selectedIndex]}}</p>
                    <p><strong>Annual mean:</strong> ${{county.MeanText[selectedIndex]}}</p>
                    <p><strong>Annual maximum:</strong> ${{county.MaxText[selectedIndex]}}</p>
                    <p><strong>Daily records:</strong> ${{Number(county.DailyRecords[selectedIndex]).toLocaleString()}}</p>
                    <p><strong>Population estimate (${{year}}):</strong> ${{county.PopulationText[selectedIndex]}}</p>`;
            }}
        """,
    )
    source.selected.js_on_change("indices", chart_update)

    map_update = CustomJS(
        args={
            "all_source": all_source,
            "source": source,
            "state_select": state_select,
            "year_slider": year_slider,
            "county_search": county_search,
            "search_target": search_target,
            "reset_signal": reset_signal,
            "county_card": county_card,
            "plot": plot,
            "mapper": mapper,
            "color_bar": color_bar,
            "full_bounds": full_bounds,
            "outline_source": outline_source,
            "state_outlines": state_outlines,
            "zoom_state": zoom_state,
        },
        code="""
                const stateChanged = cb_obj === state_select || cb_obj === reset_signal;
                const year = Math.round(year_slider.value);
                const previousSelection = source.selected.indices[0];
                const requestedGeoid = search_target.data.GEOID[0];
                const selectedGeoid = stateChanged && requestedGeoid !== ""
                    ? requestedGeoid
                    : !stateChanged && previousSelection !== undefined
                        ? source.data.GEOID[previousSelection]
                        : null;
                const token = zoom_state.data.token[0] + 1;
                zoom_state.data = {token: [token]};
                const data = all_source.data;
                const state = state_select.value || "All states";
                const meanField = `MeanCO_${year}`;
                const maxField = `MaxCO_${year}`;
                const recordsField = `DailyRecords_${year}`;
                const meanTextField = `MeanText_${year}`;
                const maxTextField = `MaxText_${year}`;
                const statusField = `Status_${year}`;
                const populationField = `Population_${year}`;
                const populationTextField = `PopulationText_${year}`;
                const indices = [];
                for (let i = 0; i < data.State.length; i++) {
                    if (state === "All states" || data.State[i] === state) indices.push(i);
                }

                const subset = {};
                for (const key of Object.keys(data)) {
                    subset[key] = indices.map((i) => data[key][i]);
                }
                subset.MeanCO = indices.map((i) => data[meanField][i]);
                subset.MaxCO = indices.map((i) => data[maxField][i]);
                subset.DailyRecords = indices.map((i) => data[recordsField][i]);
                subset.MeanText = indices.map((i) => data[meanTextField][i]);
                subset.MaxText = indices.map((i) => data[maxTextField][i]);
                subset.Status = indices.map((i) => data[statusField][i]);
                subset.Population = indices.map((i) =>
                    data[populationField] === undefined ? NaN : data[populationField][i]);
                subset.PopulationText = indices.map((i) =>
                    data[populationTextField] === undefined
                        ? "No estimate available"
                        : data[populationTextField][i]);
                source.data = subset;
                const selectionIndex = selectedGeoid === null
                    ? -1
                    : subset.GEOID.indexOf(selectedGeoid);
                source.selected.indices = selectionIndex < 0 ? [] : [selectionIndex];
                plot.title.text = `Average carbon monoxide by county (${year})`;
                color_bar.title = `Annual mean (${year}, ppm)`;

                const allMeans = data[meanField].filter(Number.isFinite);
                if (allMeans.length > 0) {
                    const high = Math.max(...allMeans);
                    mapper.low = 0;
                    mapper.high = high > 0 ? high : 1e-9;
                }

                if (stateChanged) {
                    if (requestedGeoid === "") {
                        county_search.value = "";
                        county_search.value_input = "";
                    }
                }
                if (requestedGeoid !== "") search_target.data = {GEOID: [""]};
                let targetBounds;

                if (stateChanged && state === "All states") {
                    outline_source.data = {xs: [], ys: []};
                    targetBounds = full_bounds;
                } else if (stateChanged) {
                    const paddingX = Math.max((Math.max(...subset.max_x) - Math.min(...subset.min_x)) * 0.05, 50000);
                    const paddingY = Math.max((Math.max(...subset.max_y) - Math.min(...subset.min_y)) * 0.05, 50000);
                    outline_source.data = state_outlines[state];
                    targetBounds = {
                        min_x: Math.min(...subset.min_x) - paddingX,
                        max_x: Math.max(...subset.max_x) + paddingX,
                        min_y: Math.min(...subset.min_y) - paddingY,
                        max_y: Math.max(...subset.max_y) + paddingY,
                    };
                }

                const animateRange = (range, start, end) => {
                    const initialStart = range.start;
                    const initialEnd = range.end;
                    const started = performance.now();
                    const duration = 500;

                    const step = (now) => {
                        if (zoom_state.data.token[0] !== token) return;
                        const progress = Math.min((now - started) / duration, 1);
                        const eased = progress < 0.5
                            ? 4 * progress * progress * progress
                            : 1 - Math.pow(-2 * progress + 2, 3) / 2;
                        range.start = initialStart + (start - initialStart) * eased;
                        range.end = initialEnd + (end - initialEnd) * eased;
                        if (progress < 1) requestAnimationFrame(step);
                    };

                    requestAnimationFrame(step);
                };

                if (stateChanged) {
                    animateRange(plot.x_range, targetBounds.min_x, targetBounds.max_x);
                    animateRange(plot.y_range, targetBounds.min_y, targetBounds.max_y);
                }
        """,
    )

    # State dropdown: update map + charts immediately.
    state_select.js_on_change("value", map_update)
    state_select.js_on_change("value", chart_update)
    reset_signal.js_on_change("data", map_update)
    reset_map_button.js_on_click(
        CustomJS(
            args={
                "state_select": state_select,
                "reset_signal": reset_signal,
            },
            code="""
                if (state_select.value !== "") {
                    state_select.value = "";
                } else {
                    reset_signal.data = {
                        token: [reset_signal.data.token[0] + 1],
                    };
                }
            """,
        )
    )

    # Year slider: heavy rebuild only when drag ends (no lag).
    year_slider.js_on_change("value_throttled", map_update)
    year_slider.js_on_change("value_throttled", chart_update)

    # Year slider: cheap label update while dragging.
    year_slider.js_on_change(
        "value",
        CustomJS(
            args={
                "year_slider": year_slider,
                "year_marker": year_marker,
                "population_year_marker": population_year_marker,
            },
            code=f"""
                const year = Math.round(year_slider.value);
                year_marker.location = year;
                year_marker.visible = year >= {FIRST_TREND_YEAR} && year <= {LAST_TREND_YEAR};
                population_year_marker.location = year;
                population_year_marker.visible = year >= {min(int(year) for year in population_years)}
                    && year <= {max(int(year) for year in population_years)};
            """,
        ),
    )

    controls = column(
        row(year_slider, sizing_mode="stretch_width"),
        row(
            county_search,
            state_select,
            reset_map_button,
            sizing_mode="stretch_width",
            align="end",
        ),
        sizing_mode="stretch_width",
    )
    charts_intro = Div(
        text="<h2>State trends and county readings</h2><p>Select a state above, or click a county on the map, to update both charts. The state trend uses annual site readings; the county chart uses the same selected-year means as the map.</p>",
        sizing_mode="stretch_width",
        styles=TEXT_STYLE,
    )
    county_context_intro = Div(
        text="<h2>County population and monthly context</h2><p>Select a county on the map to view its annual population estimates and compare monthly CO with temperature and precipitation for the selected year. The dashed line marks the selected year on the population trend.</p>",
        sizing_mode="stretch_width",
        styles=TEXT_STYLE,
    )
    main_layout = column(
        controls,
        map_note,
        row(plot, county_card, sizing_mode="stretch_width"),
        charts_intro,
        trend_summary,
        row(trend_plot, column(county_summary_text, county_plot), sizing_mode="stretch_width"),
        county_context_intro,
        population_plot,
        row(
            monthly_co_plot,
            temperature_plot,
            precipitation_plot,
            sizing_mode="stretch_width",
        ),
        sizing_mode="stretch_width",
    )
    comparison_layout = column(
        row(
            comparison_level,
            comparison_place_a,
            comparison_place_b,
            comparison_year,
            sizing_mode="stretch_width",
        ),
        row(
            comparison_co_plot,
            comparison_population_summary,
            sizing_mode="stretch_width",
        ),
        row(
            comparison_monthly_co_plot,
            comparison_temperature_plot,
            sizing_mode="stretch_width",
        ),
        comparison_precipitation_plot,
        sizing_mode="stretch_width",
    )
    layout = Tabs(
        tabs=[
            TabPanel(title="Dashboard", child=main_layout),
            TabPanel(title="Compare places", child=comparison_layout),
        ],
        sizing_mode="stretch_width",
    )

    page_html = file_html(layout, CDN, "CO by County")
    header_html = HEADER_FILE.read_text(encoding="utf-8")
    header_html = header_html.replace(
        'href="bokeh_dashboard.html"',
        'href="bokeh_dashboard.html" aria-current="page"',
        1,
    )
    page_html = page_html.replace(
        "</head>",
        '    <link rel="stylesheet" href="style.css">\n  </head>',
        1,
    )
    page_html = page_html.replace("<body>", f"<body>\n{header_html}", 1)
    OUTPUT_FILE.write_text(page_html, encoding="utf-8")
    print(f"Wrote {OUTPUT_FILE}")


if __name__ == "__main__":
    build_dashboard()
