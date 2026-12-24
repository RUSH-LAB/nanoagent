from datetime import date

import pytest

from plugin import openmeteo, weather
from plugin.cities import CITIES

DAY = "2026-10-27"
# temperature_2m_max, temperature_2m_min, precipitation_sum by city; every other city 20, 10, 0.
WEATHER = {"London": (14.0, 8.0, 12.5), "Mumbai": (33.0, 26.0, 12.5), "Moscow": (2.0, -3.5, 0.4)}


@pytest.fixture
def fake_open_meteo(monkeypatch: pytest.MonkeyPatch) -> None:
    """Answers from WEATHER, never from Open-Meteo, on a day that is over everywhere."""
    monkeypatch.setattr(weather, "last_full_day", lambda: date(2026, 10, 27))
    by_place = {(latitude, longitude): WEATHER.get(city, (20.0, 10.0, 0.0)) for city, _, latitude, longitude in CITIES}

    def daily(places, day):
        assert day == DAY
        return [dict(zip(openmeteo.DAILY, by_place[place])) for place in places]

    monkeypatch.setattr(openmeteo, "daily", daily)
