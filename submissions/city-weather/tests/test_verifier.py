from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import ScreenInput, ScreenOutput, WeatherInput, WeatherOutput
from plugin import city_weather, screen_cities

RAIN = {"date": "2026-10-27", "measure": "precipitation_mm", "comparison": "at_least", "threshold": 10.0}

pytestmark = pytest.mark.usefixtures("fake_open_meteo")


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def rebuilt(value, cls):
    return build_output(plain_output(value), cls)


def test_approves_the_tools_outputs(tmp_path: Path) -> None:
    given = build_output({"date": "2026-10-27"}, WeatherInput)
    assert verifier.verify_input("city_weather", given)["valid"] is True
    made = rebuilt(city_weather(given, tmp_path), WeatherOutput)
    assert verifier.verify_output("city_weather", given, made, str(tmp_path))["valid"] is True
    given = build_output(RAIN, ScreenInput)
    assert verifier.verify_input("screen_cities", given)["valid"] is True
    made = rebuilt(screen_cities(given, tmp_path), ScreenOutput)
    assert verifier.verify_output("screen_cities", given, made, str(tmp_path))["valid"] is True


def test_refuses_a_malformed_date() -> None:
    assert (
        verifier.verify_input("screen_cities", build_output({**RAIN, "date": "27/10/2026"}, ScreenInput))["valid"]
        is False
    )


def test_approves_the_reference_cities_and_refuses_any_other(tmp_path: Path) -> None:
    given = build_output(RAIN, ScreenInput)
    reference = rebuilt(screen_cities(given, tmp_path), ScreenOutput)
    assert verifier.verify_task("find-cities", given, reference, reference, str(tmp_path))["valid"] is True

    missing = replace(reference, cities=reference.cities[:1])
    verdict = verifier.verify_task("find-cities", given, missing, reference, str(tmp_path))
    assert verdict["valid"] is False and verdict["details"]["missing"] == ["Mumbai"] and verdict["score"] == 0.5

    first, second = reference.cities
    for bad, message in (
        ([second, first], None),  # a tie, out of city order
        ([first, replace(second, value=9.0)], "does not meet the threshold"),
        ([first, replace(second, value=13.0)], "most extreme first"),
        ([first, replace(second, value=12.0)], None),  # in order, but not Open-Meteo's value
    ):
        verdict = verifier.verify_task("find-cities", given, replace(reference, cities=bad), reference, str(tmp_path))
        assert verdict["valid"] is False
        assert message is None or message in verdict["message"]
    other = replace(reference, threshold=5.0)
    assert (
        "not the one asked for"
        in verifier.verify_task("find-cities", given, other, reference, str(tmp_path))["message"]
    )
