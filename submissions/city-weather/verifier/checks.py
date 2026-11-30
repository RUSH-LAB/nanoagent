"""Checks shared by the tool verifiers. Pure functions of their arguments."""

import re

DATE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$")


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else score,
        "message": message,
        "details": details,
    }


def date_problem(value):
    """``value``: a contract WeatherInput or ScreenInput."""
    if not DATE.fullmatch(value.date):
        return f"date {value.date!r} is not a date, YYYY-MM-DD"
    return None


def names_problem(cities):
    """What is wrong with the city names of a list of contract CityWeathers or CityValues, or None."""
    names = [city.city for city in cities]
    if len(set(names)) != len(names):
        return "a city is listed twice"
    if not all(city.city and city.country for city in cities):
        return "a city has no name or country"
    return None
