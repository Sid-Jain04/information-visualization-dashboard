"""Build the county-to-monitor lookup used by us_zoom_map.html."""
import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "clean"
OUTPUT = Path(__file__).with_name("co_monitor_coverage.json")


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as source:
        yield from csv.DictReader(source)


def main():
    # Count unique EPA sites by county FIPS (not rows or monitoring days).
    site_ids_by_fips = defaultdict(set)
    for row in read_csv(DATA / "epa_sites_v2.csv"):
        fips = (row.get("fips") or "").zfill(5)
        site_id = row.get("site_id")
        if fips and site_id:
            site_ids_by_fips[fips].add(site_id)

    # Use Census names for map hover labels, keyed by the same county FIPS.
    county_labels = {}
    for row in read_csv(DATA / "census_2010_2025_clean.csv"):
        fips = (row.get("fips") or "").zfill(5)
        if fips:
            county_labels[fips] = {
                "county": row.get("county", ""),
                "state": row.get("state", ""),
            }

    coverage = {
        "siteCounts": {fips: len(ids) for fips, ids in sorted(site_ids_by_fips.items())},
        "countyLabels": county_labels,
    }
    OUTPUT.write_text(json.dumps(coverage, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(ROOT)}: {sum(coverage['siteCounts'].values())} sites across {len(coverage['siteCounts'])} counties")


if __name__ == "__main__":
    main()
