"""Writes metro-route-planner's files: the agency's GTFS feed of the submission's network, one copy per case, and the verifier's routes.py (the submission's search, reading the network it is given).

    python3 gen.py <repo root>
"""

import csv
import io
import json
import sys
import zipfile
from pathlib import Path

REPO = Path(sys.argv[1])
PLUGIN = REPO / "submissions/metro-route-planner/src/plugin"
T = REPO / "tasks/metro-route-planner"

LINKS = json.loads((PLUGIN / "data/network.json").read_text())["links"]
FEED = "google_transit.zip"

# The agency's GTFS feed of the submission's network: each line's stopping patterns, run both ways all day.
COORDS = {
    "Northline": (29.8160, -95.3800), "Heights": (29.7980, -95.3980), "Downtown": (29.7604, -95.3698),
    "Midtown": (29.7406, -95.3800), "Museum District": (29.7220, -95.3900), "Medical Center": (29.7070, -95.4010),
    "NRG Park": (29.6847, -95.4107), "Fannin South": (29.6740, -95.4170), "EaDo": (29.7530, -95.3460),
    "Magnolia Park": (29.7400, -95.3110), "UH Central": (29.7199, -95.3422), "Palm Center": (29.6880, -95.3560),
    "Montrose": (29.7440, -95.3910), "Greenway": (29.7310, -95.4310), "Uptown": (29.7500, -95.4610),
    "Galleria": (29.7390, -95.4640), "Rice Village": (29.7170, -95.4180), "Clear Lake": (29.5550, -95.0930),
    "Webster": (29.5380, -95.1180),
}
# route id, short name, long name, GTFS route type (0 light rail, 3 bus), minutes between departures, patterns
ROUTES = [
    ("700", "Red", "Red Line", 0, 12, [["Northline", "Downtown", "Midtown", "Museum District", "Medical Center",
                                        "NRG Park", "Fannin South"]]),
    ("800", "Green", "Green Line", 0, 15, [["Downtown", "EaDo", "Magnolia Park"]]),
    ("900", "Purple", "Purple Line", 0, 15, [["EaDo", "UH Central", "Palm Center"]]),
    ("087", "87", "Palm Center - Medical Center", 3, 30, [["Palm Center", "Medical Center"]]),
    ("040", "40", "Heights", 3, 30, [["Northline", "Heights", "Downtown"], ["Montrose", "Heights", "Downtown"]]),
    ("025", "25", "Richmond", 3, 20, [["Midtown", "Montrose", "Greenway", "Uptown"]]),
    ("402", "Silver", "Silver Line", 3, 10, [["Uptown", "Galleria"]]),
    ("041", "41", "Kirby", 3, 30, [["Museum District", "Rice Village", "Greenway"]]),
    ("065", "65", "Bissonnet", 3, 30, [["Medical Center", "Rice Village", "Galleria"]]),
    ("249", "249", "Bay Area", 3, 60, [["Clear Lake", "Webster"]]),
]
RAIL = {"Red", "Green", "Purple", "Silver"}
MINUTES = {}
for link in LINKS:
    MINUTES[(link["a"], link["b"]), link["line"]] = MINUTES[(link["b"], link["a"]), link["line"]] = link["minutes"]
STOP_ID = {name: str(10100 + 10 * i) for i, name in enumerate(COORDS)}


def table(header, rows):
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\r\n")
    writer.writerow(header)
    writer.writerows(rows)
    return text.getvalue()


trips, stop_times, covered = [], [], set()
for route_id, short, _, _, every, patterns in ROUTES:
    line = short if short in RAIL else f"Bus {short}"
    for p, pattern in enumerate(patterns):
        for direction, stops in enumerate((pattern, pattern[::-1])):
            legs = [MINUTES[(a, b), line] for a, b in zip(stops, stops[1:])]
            covered |= {frozenset(pair) for pair in zip(stops, stops[1:])}
            for k, depart in enumerate(range(5 * 60 + 30, 23 * 60 + 1, every)):
                trip_id = f"{route_id}{p}{direction}{k:03d}"
                trips.append([route_id, "ALL", trip_id, stops[-1], direction])
                at = depart
                for seq, stop in enumerate(stops, 1):
                    clock = f"{at // 60:02d}:{at % 60:02d}:00"
                    stop_times.append([trip_id, clock, clock, STOP_ID[stop], seq])
                    if seq < len(stops):
                        at += legs[seq - 1]
assert covered == {frozenset((link["a"], link["b"])) for link in LINKS}, "the feed's patterns must ride every link"
FILES_IN_FEED = {
    "agency.txt": table(["agency_id", "agency_name", "agency_url", "agency_timezone", "agency_lang"],
                        [["CT", "City Transit", "https://transit.example.org", "America/Chicago", "en"]]),
    "stops.txt": table(["stop_id", "stop_name", "stop_lat", "stop_lon", "location_type"],
                       [[STOP_ID[n], n, f"{lat:.4f}", f"{lon:.4f}", 0] for n, (lat, lon) in COORDS.items()]),
    "routes.txt": table(["route_id", "agency_id", "route_short_name", "route_long_name", "route_type"],
                        [[r, "CT", short, long_name, kind] for r, short, long_name, kind, _, _ in ROUTES]),
    "calendar.txt": table(["service_id", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
                           "start_date", "end_date"], [["ALL", 1, 1, 1, 1, 1, 1, 1, "20260105", "20261231"]]),
    "trips.txt": table(["route_id", "service_id", "trip_id", "trip_headsign", "direction_id"], trips),
    "stop_times.txt": table(["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence"], stop_times),
}
buffer = io.BytesIO()
with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as feed:
    for name, text in FILES_IN_FEED.items():
        info = zipfile.ZipInfo(name, date_time=(2026, 11, 2, 4, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        feed.writestr(info, text)
for case in ("001", "002", "003", "004", "005"):
    folder = T / f"use-cases/files/{case}"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "ride_times.csv").unlink(missing_ok=True)
    (folder / FEED).write_bytes(buffer.getvalue())
    path = T / f"use-cases/{case}.json"
    spec = json.loads(path.read_text(encoding="utf-8"))
    spec["files"] = {FEED: f"use-cases/files/{case}/{FEED}"}
    path.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

# The submission's routes.py from ride() to shortest(), unchanged; its tools (which need the plugin's contract)
# are left out, and its GRAPH, built from the bundled network, is built by load() from the links given.
source = (PLUGIN / "routes.py").read_text()
start, end = source.index("def _stop"), source.index("def list_stops")
graph = source[source.index("GRAPH: dict"):source.index("\n\n\ndef _stop")]
loop = graph.split("\n", 1)[1].replace("for link in LINKS", "for link in links")
text = ('"""The submission\'s routes and their search, over the network load() is given."""\n\n'
        "import heapq\nimport itertools\n\n" + graph.split("\n", 1)[0] + "\n\n\ndef load(links):\n"
        "    GRAPH.clear()\n" + "".join("    " + line + "\n" for line in loop.splitlines()) + "\n\n"
        + source[start:end].rstrip() + "\n")
(T / "verifiers").mkdir(parents=True, exist_ok=True)
(T / "verifiers/routes.py").write_text(text)
