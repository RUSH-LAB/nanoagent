from __future__ import annotations

from pathlib import Path

import pytest

from contract import ChangesInput, DropsInput, PriceChange
from plugin import price_changes, screen_drops

WEEK = ChangesInput(as_of="2026-10-27", days=5)


def test_prices_every_member_over_the_window_by_symbol(tmp_path: Path) -> None:
    output = price_changes(WEEK, tmp_path)
    assert [change.symbol for change in output.changes] == ["AAA", "BBB", "CCC"]
    assert output.changes[0] == PriceChange(
        symbol="AAA", name="Aaa Inc.", start_date="2026-10-20", start_close=100.0, end_close=94.5, change_percent=-5.5
    )
    assert [change.change_percent for change in output.changes] == [-5.5, -5.0, 2.0]


def test_screens_drops_at_or_past_the_threshold_largest_first(tmp_path: Path) -> None:
    output = screen_drops(DropsInput(as_of="2026-10-27", days=5, min_drop_percent=5), tmp_path)
    assert [change.symbol for change in output.drops] == ["AAA", "BBB"]
    assert screen_drops(DropsInput(as_of="2026-10-27", days=5, min_drop_percent=5.5), tmp_path).drops[0].symbol == "AAA"
    assert screen_drops(DropsInput(as_of="2026-10-27", days=1, min_drop_percent=5), tmp_path).drops == [
        PriceChange(
            symbol="BBB",
            name="Bbb Corp.",
            start_date="2026-10-26",
            start_close=44.0,
            end_close=38.0,
            change_percent=-13.64,
        )
    ]


@pytest.mark.parametrize(
    ("as_of", "days", "message"),
    [
        ("2026-10-28", 5, "has not closed"),
        ("2026-10-25", 5, "must be a trading day"),
        ("2026-10-27", 0, "between 1 and 20"),
        ("2026-10-22", 5, "only 4 closes"),
    ],
)
def test_refuses_a_window_it_cannot_price(tmp_path: Path, as_of: str, days: int, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        price_changes(ChangesInput(as_of=as_of, days=days), tmp_path)
