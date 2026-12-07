"""Writes quake-finder's use cases and verifiers from the catalog saved by fetch.py, and checks that no case is
degenerate. Each verifier holds the catalog events near its question (a day either side of the local year, 25 km
farther, 0.1 lower), as USGS gave them.

python3 gen.py <task folder>
"""

import json
import sys
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import quakes  # noqa: E402
from found import answer  # noqa: E402
from quakes import CITIES, DAY_MS, days_from_civil, distance_km, local_year, magnitude  # noqa: E402

SAVED = json.loads((Path(__file__).parent / "events.json").read_text())
CASES = {
    "001": ("Tokyo", 1995, "5.0", 200,
            "For a talk on Tokyo's earthquake history I want every quake of magnitude 5.0 or more within 200 km of the"
            " city during 1995, by the Japanese calendar year, so Tokyo time. Use the USGS catalog. Which was the"
            " largest and which was the closest?"),
    "002": ("Kathmandu", 2015, "6.0", 300,
            "Which earthquakes of magnitude 6.0 or above hit within 300 km of Kathmandu in 2015 (Nepal time)? Please go"
            " by the USGS earthquake catalog and tell me the largest and the closest one."),
    "003": ("Lima", 2007, "6.0", 400,
            "I'm writing about the 2007 Pisco earthquake. From the USGS catalog, list every quake of magnitude 6.0 or more within 400 km"
            " of Lima during 2007 in Lima's local time, and say which was largest and which was closest to the city."),
    "004": ("Jakarta", 2017, "5.0", 200,
            "My company is reviewing seismic risk for our Jakarta office. Using the USGS catalog, how many earthquakes of"
            " magnitude 5.0 or greater happened within 200 km of Jakarta in 2017, local time, which ones, and which was"
            " the largest and the closest?"),
    "005": ("Manila", 2013, "5.0", 600,
            "Pull the quakes from USGS for me: magnitude 5.0 and up, within 600 km of Manila, over calendar year 2013 as"
            " Manila counts it (Philippine time, not UTC). I need the list plus the largest and the closest."),
}


def near(city, year, least, radius):
    lat, lon, _ = CITIES[city]
    start, end = local_year(city, year)
    return [(e["id"], e["time_ms"], e["mag"], e["lat"], e["lon"]) for e in SAVED[city]
            if start - DAY_MS <= e["time_ms"] < end + DAY_MS and magnitude(e["mag"]) >= magnitude(least) - magnitude("0.1")
            and distance_km(lat, lon, e["lat"], e["lon"]) <= radius + 25]


inputs = {}
for case, (city, year, least, radius, prompt) in CASES.items():
    events = near(city, year, least, radius)
    inputs[case] = (city, year, least, radius, events)
    (task / f"use-cases/{case}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "hosts": ["earthquake.usgs.gov"]}, indent=2) + "\n")
    rows = "".join(f"    {e!r},\n" for e in events)
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of quake-finder: magnitude {least}+ within {radius} km of {city}, local year {year}."""\n\n'
        "from found import answer, check_answer\n\n"
        "# The USGS catalog events near the question, saved once: (id, time in ms, magnitude, latitude, longitude).\n"
        f"EVENTS = [\n{rows}]\n"
        f'EXPECTED = answer("{city}", {year}, "{least}", {radius}, EVENTS)\n\n\n'
        "def check(run):\n    return check_answer(run, EXPECTED)\n")
    print(case, answer(*inputs[case]))


def changes(label, mistake):
    found = [case for case, args in inputs.items() if mistake(*args) != answer(*args)]
    assert found, label
    print(f"{label}: changes cases {found}")


def patched(**names):
    def run(*args):
        saved = {name: getattr(quakes, name) for name in names}
        import found
        saved_found = {name: getattr(found, name) for name in names if hasattr(found, name)}
        for name, value in names.items():
            setattr(quakes, name, value)
            if name in saved_found:
                setattr(found, name, value)
        try:
            return answer(*args)
        finally:
            for name, value in saved.items():
                setattr(quakes, name, value)
            for name, value in saved_found.items():
                setattr(found, name, value)
    return run


changes("the UTC year, not the local one", patched(
    local_year=lambda c, y: (days_from_civil(y, 1, 1) * DAY_MS, days_from_civil(y + 1, 1, 1) * DAY_MS)))
changes("the offset applied the wrong way", patched(
    local_year=lambda c, y: tuple(t + 2 * CITIES[c][2] * 60_000 for t in local_year(c, y))))
changes("magnitude equal to the minimum left out", lambda c, y, m, r, e: answer(c, y, f"{float(m) + 0.01:.2f}", r, e))
changes("largest tie to the latest", patched(largest=lambda es: max(es, key=lambda e: (magnitude(e.magnitude), e.time_ms))))
