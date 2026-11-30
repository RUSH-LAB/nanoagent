from __future__ import annotations

import io
import json

import pytest

from plugin import openmeteo


class Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


def answering(body):
    return lambda request, timeout: Response(json.dumps(body).encode())


def day(time="2026-10-27", precipitation=0.4):
    return {
        "daily": {
            "time": [time],
            "temperature_2m_max": [2.0],
            "temperature_2m_min": [-3.5],
            "precipitation_sum": [precipitation],
        }
    }


def test_gives_each_place_its_day_in_order() -> None:
    values = openmeteo.daily([(1.0, 2.0), (3.0, 4.0)], "2026-10-27", opener=answering([day(), day(precipitation=5.0)]))
    assert [value["precipitation_sum"] for value in values] == [0.4, 5.0]


@pytest.mark.parametrize(
    ("body", "message"),
    [
        ({"error": True, "reason": "out of allowed range"}, "refused"),
        ([day()], "for 1 places, not 2"),
        ([day(), day(precipitation=None)], "no full day"),
    ],
)
def test_raises_on_a_refused_or_partial_answer(body, message) -> None:
    with pytest.raises(RuntimeError, match=message):
        openmeteo.daily([(1.0, 2.0), (3.0, 4.0)], "2026-10-27", opener=answering(body))
