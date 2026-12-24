from __future__ import annotations

import io
import json

import pytest

from plugin import nasdaq


class Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


def answering(body: dict):
    return lambda request, timeout: Response(json.dumps(body).encode())


def test_returns_the_data_of_a_successful_answer() -> None:
    body = {"data": {"symbol": "AAPL"}, "status": {"rCode": 200}}
    assert nasdaq.get_data("https://api.nasdaq.com/x", opener=answering(body)) == {"symbol": "AAPL"}


def test_raises_on_an_unsuccessful_answer() -> None:
    body = {"data": None, "status": {"rCode": 400, "bCodeMessage": [{"errorMessage": "Symbol not exists"}]}}
    with pytest.raises(RuntimeError, match="did not answer"):
        nasdaq.get_data("https://api.nasdaq.com/x", opener=answering(body))
