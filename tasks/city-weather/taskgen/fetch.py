"""Saves once what Open-Meteo gives for the 40 cities: each name's first geocoding result, and the archive's values at
those coordinates on each case's day, the facts the verifiers hold, plus the values a plausible mistake would read
(UTC days, rain only).

python3 fetch.py <task folder>  ->  facts.json beside this script
"""

import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve().parent.parent / "submissions/city-weather/src/plugin"))
from cities import CITIES  # noqa: E402

DAYS = ["2025-01-15", "2025-07-20", "2025-02-10", "2025-03-03", "2025-11-18"]
DAILY = "temperature_2m_max,temperature_2m_min,precipitation_sum,rain_sum"
AGENT = {"User-Agent": "city-weather-taskgen/0.2"}


def get(url, query):
    request = urllib.request.Request(f"{url}?{urllib.parse.urlencode(query)}", headers=AGENT)
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


places = {}
for name, country, *_ in CITIES:
    first = get("https://geocoding-api.open-meteo.com/v1/search", {"name": name, "count": 1})["results"][0]
    places[name] = {"latitude": first["latitude"], "longitude": first["longitude"], "country": first.get("country"),
                    "expected_country": country}
    time.sleep(0.5)


def fetch(day, timezone):
    body = get("https://archive-api.open-meteo.com/v1/archive", {
        "latitude": ",".join(str(p["latitude"]) for p in places.values()),
        "longitude": ",".join(str(p["longitude"]) for p in places.values()),
        "start_date": day, "end_date": day, "daily": DAILY, "timezone": timezone})
    return {name: {k: a["daily"][k][0] for k in DAILY.split(",")} for name, a in zip(places, body)}


facts = {"places": places}
for day in DAYS:
    facts[day] = {"auto": fetch(day, "auto")}
    time.sleep(3)
    facts[day]["GMT"] = fetch(day, "GMT")
    time.sleep(3)
(Path(__file__).parent / "facts.json").write_text(json.dumps(facts, indent=1) + "\n")
for name, p in places.items():
    if p["country"] != p["expected_country"]:
        print("first result elsewhere:", name, p)
print("saved", len(DAYS), "days")
