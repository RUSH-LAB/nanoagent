"""Every request this plugin makes of Open-Meteo's historical weather API, archive-api.open-meteo.com:
one request for every city's day, each city's day in its own time zone."""

from __future__ import annotations

import json
import urllib.parse
import urllib.request

API = "https://archive-api.open-meteo.com/v1/archive"
HEADERS = {"User-Agent": "nanoagent-city-weather/0.1"}
TIMEOUT = 60  # seconds a request may go without an answer
DAILY = ("temperature_2m_max", "temperature_2m_min", "precipitation_sum")


def daily(places: list[tuple[float, float]], day: str, opener=urllib.request.urlopen) -> list[dict[str, float]]:
    """Each (latitude, longitude)'s DAILY values on ``day``, in the order given; raises on a missing one."""
    query = urllib.parse.urlencode(
        {
            "latitude": ",".join(str(latitude) for latitude, _ in places),
            "longitude": ",".join(str(longitude) for _, longitude in places),
            "start_date": day,
            "end_date": day,
            "daily": ",".join(DAILY),
            "timezone": "auto",
        }
    )
    with opener(urllib.request.Request(f"{API}?{query}", headers=HEADERS), timeout=TIMEOUT) as response:
        body = json.load(response)
    if isinstance(body, dict) and body.get("error"):
        raise RuntimeError(f"Open-Meteo refused {day}: {body.get('reason')}")
    answers = body if isinstance(body, list) else [body]
    if len(answers) != len(places):
        raise RuntimeError(f"Open-Meteo answered for {len(answers)} places, not {len(places)}")
    days = []
    for (latitude, longitude), answer in zip(places, answers):
        values = {name: answer["daily"][name][0] for name in DAILY}
        if answer["daily"]["time"] != [day] or None in values.values():
            raise RuntimeError(f"Open-Meteo has no full day {day} at {latitude}, {longitude}")
        days.append(values)
    return days
