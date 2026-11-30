from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from contract import CityValue, CityWeather, Comparison, ScreenInput, ScreenOutput, WeatherInput, WeatherOutput
from plugin import openmeteo
from plugin.cities import CITIES


def last_full_day() -> date:
    """The latest day that is over everywhere: a day ends last at UTC-12, noon UTC the next day."""
    return (datetime.now(UTC) - timedelta(hours=12)).date() - timedelta(days=1)


def checked_day(day: str) -> str:
    if date.fromisoformat(day) > last_full_day():
        raise ValueError(f"{day} is not over in every city yet: the latest such day is {last_full_day()}")
    return day


def weather_on(day: str) -> list[CityWeather]:
    values = openmeteo.daily([(latitude, longitude) for _, _, latitude, longitude in CITIES], day)
    return [
        CityWeather(
            city=city,
            country=country,
            temperature_max_c=value["temperature_2m_max"],
            temperature_min_c=value["temperature_2m_min"],
            precipitation_mm=value["precipitation_sum"],
        )
        for (city, country, _, _), value in zip(CITIES, values)
    ]


def city_weather(given: WeatherInput, workspace: Path) -> WeatherOutput:
    return WeatherOutput(date=given.date, cities=weather_on(checked_day(given.date)))


def screen_cities(given: ScreenInput, workspace: Path) -> ScreenOutput:
    at_least = given.comparison is Comparison.AT_LEAST
    cities = []
    for weather in weather_on(checked_day(given.date)):
        value = getattr(weather, given.measure.value)
        if value >= given.threshold if at_least else value <= given.threshold:
            cities.append(CityValue(city=weather.city, country=weather.country, value=value))
    cities.sort(key=lambda city: (-city.value if at_least else city.value, city.city))
    return ScreenOutput(
        date=given.date, measure=given.measure, comparison=given.comparison, threshold=given.threshold, cities=cities
    )
