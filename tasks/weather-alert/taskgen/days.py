"""Every city's local calendar days of 2025 from the cached ERA5 hours, aggregated by the student's rules.aggregate:
the UTC hours converted to wall-clock time in the city's zone (23 or 25 hours on a clock change). Also each local day
as a fixed-offset day (what timezone=auto gives) and as the UTC day, for the mistakes."""

import json
import sys
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
SOURCES = ("temperature_2m", "relative_humidity_2m", "precipitation", "wind_speed_10m")


def load(repo):
    sys.path.insert(0, str(Path(repo) / "submissions/weather-alert/verifier"))
    import rules
    cities = json.loads((Path(repo) / "submissions/weather-alert/src/plugin/data/cities.json").read_text(encoding="utf-8"))
    return rules, cities


def hours(city):
    data = json.loads((HERE / "cache" / f"{city['name']}.json").read_text(encoding="utf-8"))
    out = []
    for i, stamp in enumerate(data["hourly"]["time"]):
        moment = datetime.fromisoformat(stamp).replace(tzinfo=timezone.utc)
        out.append((moment, {v: None if data["hourly"][v][i] is None else Decimal(str(data["hourly"][v][i]))
                             for v in SOURCES}))
    return out, data["utc_offset_seconds"]


def day_rows(city, date, how="local"):
    """The hourly rows of the city's ``date`` (YYYY-MM-DD): local wall clock, a fixed offset (the zone's offset at
    noon on the first of January... no: at the start of 2025-01-01 local), or UTC."""
    rows, _ = hours(city)
    zone = ZoneInfo(city["timezone"])
    if how == "utc":
        return [r for m, r in rows if m.strftime("%Y-%m-%d") == date]
    if how == "fixed":
        offset = datetime(2025, 1, 1, tzinfo=zone).utcoffset()
        return [r for m, r in rows if (m + offset).strftime("%Y-%m-%d") == date]
    return [r for m, r in rows if m.astimezone(zone).strftime("%Y-%m-%d") == date]


def every_day(repo):
    """{(city, date): DayMetrics} for every local day of 2025."""
    rules, cities = load(repo)
    out = {}
    for city in cities:
        rows, _ = hours(city)
        zone = ZoneInfo(city["timezone"])
        by_day = {}
        for moment, row in rows:
            by_day.setdefault(moment.astimezone(zone).strftime("%Y-%m-%d"), []).append(row)
        for date, day in by_day.items():
            if date.startswith("2025"):
                out[city["name"], date] = rules.aggregate(city["name"], day)
    return out


if __name__ == "__main__":
    days = every_day(sys.argv[1])
    print(len(days), "city days")
    winds = sorted((d, c) for (c, d), m in days.items() if m.max_wind_kmh == Decimal("40.2"))
    print("max wind 40.2 km/h:", winds[:40])
    hot = sorted((d, c) for (c, d), m in days.items() if m.max_temp_c == Decimal("35.0"))
    print("max temp 35.0 C:", hot[:40])
    odd = sorted((d, c, m.hours) for (c, d), m in days.items() if m.hours != 24)
    print("23/25 hour days:", odd[:20])
    wet = sorted((d, c, m.rain_mm) for (c, d), m in days.items() if Decimal("25.3") <= (m.rain_mm or 0) <= Decimal("25.5"))
    print("rain near 1 in:", wet)
