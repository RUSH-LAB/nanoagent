from datetime import date
from decimal import Decimal

import pytest

from plugin import changes, nasdaq

TODAY = date(2026, 10, 28)
# Trading days from Oct 19 to Oct 27, 2026: the week to the 27th starts on the 20th.
SESSIONS = [date(2026, 10, day) for day in (19, 20, 21, 22, 23, 26, 27, 28)]
CLOSES = {
    "AAA": ["100", "100", "99", "98", "97", "96", "94.50", "90"],  # -5.50% over the week
    "BBB": ["50", "40", "41", "42", "43", "44", "38", "39"],  # -5.00%
    "CCC": ["10", "10", "10", "10", "10", "10", "10.20", "9"],  # +2.00%
}
NAMES = {"AAA": "Aaa Inc.", "BBB": "Bbb Corp.", "CCC": "Ccc Ltd."}


@pytest.fixture(autouse=True)
def fake_nasdaq(monkeypatch: pytest.MonkeyPatch) -> None:
    """Tests answer from these closes, never from Nasdaq; today is TODAY, whose close is not final."""
    monkeypatch.setattr(changes, "today", lambda: TODAY)
    monkeypatch.setattr(nasdaq, "nasdaq100", lambda: [(symbol, NAMES[symbol]) for symbol in ("CCC", "BBB", "AAA")])

    def closes(symbol, start, today):
        assert today == TODAY
        return {day: Decimal(close) for day, close in zip(SESSIONS, CLOSES[symbol]) if start <= day <= today}

    monkeypatch.setattr(nasdaq, "closes", closes)
