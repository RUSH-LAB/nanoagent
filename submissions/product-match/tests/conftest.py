"""Offline fixtures: a small gold standard in the WDC file's own format, made up here, so the tests never
download the real file and the repository never ships it."""

from __future__ import annotations

import gzip
import hashlib
import json

import pytest

from plugin import wdc
from verifier import rules

FIXTURE_BATCHES = 9  # 27 same-product and 63 different-product pairs are needed; the fixture has 30 and 70


def fixture_rows(same: int = 30, different: int = 70) -> list[dict]:
    rows = []
    for index in range(same + different):
        model = f"X{100 + index}"
        left = {
            "title": f' "Acme Camera {model} 24MP"@en Body - Shop A"@en',
            "brand": '"Acme"@en',
            "price": "USD 499.00" if index % 2 else None,
            "description": '"' + "Great camera. " * 40 + '"@en ',
        }
        right_model = model if index < same else f"Y{900 - index}"
        right = {
            "title": f"Acme {right_model} digital camera kit with 18-55mm lens",
            "brand": None,
            "price": None,
            "description": None,
        }
        row = {"pair_id": f"{1000 + index}#{5000 + index}", "label": "1" if index < same else "0"}
        for key, value in left.items():
            row[f"{key}_left"] = value
        for key, value in right.items():
            row[f"{key}_right"] = value
        rows.append(row)
    return rows


def gzipped(rows: list[dict]) -> bytes:
    return gzip.compress("\n".join(json.dumps(row) for row in rows).encode("utf-8"), mtime=0)


FIXTURE = gzipped(fixture_rows())
FIXTURE_SHA256 = hashlib.sha256(FIXTURE).hexdigest()


@pytest.fixture(autouse=True)
def offline(monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest):
    """Every test reads the fixture, unless it is marked network."""
    wdc.load.cache_clear()
    if request.node.get_closest_marker("network"):
        yield
        wdc.load.cache_clear()
        return
    monkeypatch.setattr(wdc, "fetch_bytes", lambda: FIXTURE)
    monkeypatch.setattr(wdc, "SOURCE_SHA256", FIXTURE_SHA256)
    monkeypatch.setattr(wdc, "BATCHES", FIXTURE_BATCHES)
    monkeypatch.setattr(rules, "SOURCE_SHA256", FIXTURE_SHA256)
    monkeypatch.setattr(rules, "BATCHES", FIXTURE_BATCHES)
    yield
    wdc.load.cache_clear()
