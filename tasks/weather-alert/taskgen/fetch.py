"""Fetches 2025 hourly ERA5 weather (UTC, a day wider each side) for the student's 30 cities from the Open-Meteo
archive, once, into cache/<city>.json beside this script: python3 fetch.py <repo>. Each city is found as the skill
says, by its name's first Open-Meteo geocoding result, and queried at that result's coordinates: the archive adjusts
temperatures to the elevation at the exact point asked for, so other coordinates in the same grid cell give other
values."""

import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(sys.argv[1])
CACHE = Path(__file__).resolve().parent / "cache"
API = "https://archive-api.open-meteo.com/v1/archive"
GEOCODING = "https://geocoding-api.open-meteo.com/v1/search"
VARIABLES = "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m"


def get(url, params):
    with urllib.request.urlopen(f"{url}?{urllib.parse.urlencode(params)}", timeout=60) as response:
        return json.loads(response.read())


CACHE.mkdir(exist_ok=True)
for city in json.loads((REPO / "submissions/weather-alert/src/plugin/data/cities.json").read_text(encoding="utf-8")):
    target = CACHE / f"{city['name']}.json"
    if target.exists():
        continue
    found = get(GEOCODING, {"name": city["name"], "count": 1})["results"][0]
    assert found["timezone"] == city["timezone"], (city["name"], found)
    data = get(API, {"latitude": found["latitude"], "longitude": found["longitude"], "start_date": "2024-12-31",
                     "end_date": "2026-01-01", "hourly": VARIABLES, "timezone": "GMT", "models": "era5"})
    data["geocoded"] = {key: found[key] for key in ("name", "country", "latitude", "longitude", "timezone")}
    target.write_text(json.dumps(data), encoding="utf-8")
    print(city["name"], found["country"], found["latitude"], found["longitude"])
    time.sleep(1)
