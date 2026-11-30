"""The download is tried three times at Mannheim, then three times at the mirror, before it fails
(offline: urlopen is replaced)."""

from __future__ import annotations

import io
import urllib.error

import pytest

from plugin import wdc

# conftest replaces fetch_bytes with the fixture file for every test: keep the real one.
FETCH = wdc.fetch_bytes


def flaky(failures: int, calls: list[str]):
    def urlopen(request, timeout):
        calls.append(request.full_url)
        if len(calls) <= failures:
            raise urllib.error.URLError("EOF occurred in violation of protocol")
        return io.BytesIO(b"data")

    return urlopen


def test_a_dropped_connection_is_tried_again(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []
    monkeypatch.setattr(wdc.urllib.request, "urlopen", flaky(2, calls))
    monkeypatch.setattr(wdc.time, "sleep", lambda seconds: None)
    assert FETCH() == b"data"
    assert calls == [wdc.SOURCE_URL] * 3


def test_three_failures_at_mannheim_move_to_the_mirror(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []
    monkeypatch.setattr(wdc.urllib.request, "urlopen", flaky(4, calls))
    monkeypatch.setattr(wdc.time, "sleep", lambda seconds: None)
    assert FETCH() == b"data"
    assert calls == [wdc.SOURCE_URL] * 3 + [wdc.MIRROR_URL] * 2


def test_six_failures_raise(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []
    monkeypatch.setattr(wdc.urllib.request, "urlopen", flaky(6, calls))
    monkeypatch.setattr(wdc.time, "sleep", lambda seconds: None)
    with pytest.raises(urllib.error.URLError):
        FETCH()
    assert calls == [wdc.SOURCE_URL] * 3 + [wdc.MIRROR_URL] * 3
