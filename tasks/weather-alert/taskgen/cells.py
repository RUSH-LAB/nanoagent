"""Checks that each case city's first Open-Meteo geocoding result falls in the same ERA5 grid cell as the cached
coordinates, and that its time zone is the cached one: python3 cells.py <repo>"""

import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(sys.argv[1])
HERE = Path(__file__).resolve().parent
NAMES = ["Phoenix", "Houston", "Denver", "Mexico City", "Toronto", "Vancouver", "Cairo", "Tokyo", "Seoul", "Sydney",
         "Auckland", "Singapore", "Perth", "Bangkok", "Jakarta", "Mumbai", "London", "Madrid", "Athens", "Oslo",
         "Reykjavik", "Santiago", "Buenos Aires", "Cape Town"]
cities = {c["name"]: c for c in json.loads((REPO / "submissions/weather-alert/src/plugin/data/cities.json").read_text())}


def get(url, params):
    with urllib.request.urlopen(f"{url}?{urllib.parse.urlencode(params)}", timeout=60) as response:
        return json.loads(response.read())


bad = False
for name in NAMES:
    found = get("https://geocoding-api.open-meteo.com/v1/search", {"name": name, "count": 1})["results"][0]
    cell = get("https://archive-api.open-meteo.com/v1/archive", {
        "latitude": found["latitude"], "longitude": found["longitude"], "start_date": "2025-01-01",
        "end_date": "2025-01-01", "hourly": "temperature_2m", "models": "era5"})
    cached = json.loads((HERE / "cache" / f"{name}.json").read_text())
    same = (cell["latitude"], cell["longitude"]) == (cached["latitude"], cached["longitude"])
    zone = found["timezone"] == cities[name]["timezone"]
    print(f"{name:14} {found['country']:22} {found['latitude']:9.4f} {found['longitude']:10.4f} cell "
          f"{'same' if same else 'DIFFERENT'} zone {'same' if zone else found['timezone']}")
    bad |= not (same and zone)
    time.sleep(0.5)
sys.exit(1 if bad else 0)
