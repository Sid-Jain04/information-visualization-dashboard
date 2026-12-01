from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[2]
data = root / "data"
epa = pd.read_csv(data / "clean/epa_site_day_v2.csv", dtype={"fips": str})
nyc = epa[epa.fips.isin(["36005", "36047", "36061", "36081", "36085"])]
nyc["month"] = pd.to_datetime(nyc.date).dt.to_period("M")
last_month = nyc.month.max()
monthly = nyc[nyc.month >= last_month - 35].groupby("month").co_mean.mean().dropna().rename("co_ppm").reset_index()
monthly["month"] = monthly.month.astype(str)
monthly.to_csv(data / "nyc_co_monthly.csv", index=False)
print(f"Wrote {len(monthly)} monthly averages to data/nyc_co_monthly.csv")
