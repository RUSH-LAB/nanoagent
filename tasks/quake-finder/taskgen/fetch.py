"""Saves once what the USGS Earthquake Catalog (earthquake.usgs.gov FDSN event service) gives around each city:
every event with a magnitude of 4.4 or more within 1000 km, 1989-12-30 to 2025-01-02. gen.py picks the cases and
the events each verifier holds from this.

python3 fetch.py  ->  events.json beside this script
"""

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

CITIES = {
    "Tokyo": (35.6895, 139.6917), "Manila": (14.5995, 120.9842), "Jakarta": (-6.2088, 106.8456),
    "Kathmandu": (27.7172, 85.324), "Lima": (-12.0464, -77.0428), "Honolulu": (21.3069, -157.8583),
    "Reykjavik": (64.1466, -21.9426), "Taipei": (25.033, 121.5654),
}


def fetch(lat, lon, start, end, minmag):
    query = urllib.parse.urlencode({
        "format": "geojson", "orderby": "time-asc", "limit": "20000", "latitude": f"{lat:.4f}",
        "longitude": f"{lon:.4f}", "maxradiuskm": "1000", "minmagnitude": minmag, "starttime": start, "endtime": end,
    })
    request = urllib.request.Request(f"https://earthquake.usgs.gov/fdsnws/event/1/query?{query}",
                                     headers={"User-Agent": "quake-finder-taskgen/0.1"})
    with urllib.request.urlopen(request, timeout=120) as response:
        body = json.loads(response.read().decode(), parse_float=str)
    return [{"id": f["id"], "time_ms": int(f["properties"]["time"]), "mag": str(f["properties"]["mag"]),
             "lat": float(f["geometry"]["coordinates"][1]), "lon": float(f["geometry"]["coordinates"][0]),
             "place": f["properties"].get("place") or ""}
            for f in body["features"] if f["properties"].get("mag") is not None]


events = {}
for city, (lat, lon) in CITIES.items():
    events[city] = []
    for start, end in [("1989-12-30", "2002-01-01"), ("2002-01-01", "2014-01-01"), ("2014-01-01", "2025-01-02")]:
        events[city] += fetch(lat, lon, start, end, "4.4")
        time.sleep(2)
    print(city, len(events[city]))
(Path(__file__).parent / "events.json").write_text(json.dumps(events) + "\n")
