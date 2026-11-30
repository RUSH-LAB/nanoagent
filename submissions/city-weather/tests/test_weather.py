from __future__ import annotations

from pathlib import Path

import pytest

from contract import CityValue, Comparison, Measure, ScreenInput, WeatherInput
from plugin import city_weather, screen_cities
from plugin.cities import CITIES

pytestmark = pytest.mark.usefixtures("fake_open_meteo")


def screen(measure: Measure, comparison: Comparison, threshold: float, tmp_path: Path) -> list[CityValue]:
    given = ScreenInput(date="2026-10-27", measure=measure, comparison=comparison, threshold=threshold)
    return screen_cities(given, tmp_path).cities


def test_gives_every_city_by_name(tmp_path: Path) -> None:
    cities = city_weather(WeatherInput(date="2026-10-27"), tmp_path).cities
    assert [city.city for city in cities] == sorted(city for city, *_ in CITIES)
    london = next(city for city in cities if city.city == "London")
    assert (london.temperature_max_c, london.temperature_min_c, london.precipitation_mm) == (14.0, 8.0, 12.5)


def test_screens_at_least_highest_first_ties_by_city(tmp_path: Path) -> None:
    assert screen(Measure.PRECIPITATION_MM, Comparison.AT_LEAST, 12.5, tmp_path) == [
        CityValue(city="London", country="United Kingdom", value=12.5),
        CityValue(city="Mumbai", country="India", value=12.5),
    ]
    assert [c.city for c in screen(Measure.TEMPERATURE_MAX_C, Comparison.AT_LEAST, 25, tmp_path)] == ["Mumbai"]


def test_screens_at_most_lowest_first(tmp_path: Path) -> None:
    assert screen(Measure.TEMPERATURE_MIN_C, Comparison.AT_MOST, 8.0, tmp_path) == [
        CityValue(city="Moscow", country="Russia", value=-3.5),
        CityValue(city="London", country="United Kingdom", value=8.0),
    ]


def test_refuses_a_day_not_over_everywhere(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="not over in every city"):
        city_weather(WeatherInput(date="2026-10-28"), tmp_path)
