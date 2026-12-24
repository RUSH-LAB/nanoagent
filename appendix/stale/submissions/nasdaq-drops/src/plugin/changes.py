from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

from contract import ChangesInput, ChangesOutput, DropsInput, DropsOutput, PriceChange
from plugin import nasdaq

MAX_DAYS = 20
WORKERS = 8  # requests to Nasdaq at once
CENT = Decimal("0.01")
NEW_YORK = ZoneInfo("America/New_York")


def today() -> date:
    return datetime.now(NEW_YORK).date()


def window(as_of: str, days: int) -> date:
    """``as_of`` as a date, once the window is one this plugin can price."""
    end = date.fromisoformat(as_of)
    if not 1 <= days <= MAX_DAYS:
        raise ValueError(f"days must be between 1 and {MAX_DAYS}")
    if end >= today():
        raise ValueError(f"as_of {as_of} has not closed yet: it must be before today in New York, {today()}")
    return end


def price_change(symbol: str, name: str, end: date, days: int, now: date) -> PriceChange:
    # Twice the trading days, and two weeks more for holidays, reach back past the window's start.
    series = nasdaq.closes(symbol, end - timedelta(days=2 * days + 14), now)
    sessions = sorted(day for day in series if day <= end)
    if not sessions or sessions[-1] != end:
        raise ValueError(f"Nasdaq has no close for {symbol} on {end}: as_of must be a trading day")
    if len(sessions) <= days:
        raise ValueError(f"Nasdaq has only {len(sessions)} closes for {symbol} up to {end}, not {days + 1}")
    start = sessions[-1 - days]
    first, last = series[start], series[end]
    return PriceChange(
        symbol=symbol,
        name=name,
        start_date=start.isoformat(),
        start_close=float(first),
        end_close=float(last),
        change_percent=float(((last / first - 1) * 100).quantize(CENT, ROUND_HALF_EVEN)),
    )


def nasdaq100_changes(end: date, days: int) -> list[PriceChange]:
    """Every current Nasdaq-100 stock's change over the ``days`` trading days ending ``end``, by symbol."""
    members = sorted(nasdaq.nasdaq100())
    now = today()
    with ThreadPoolExecutor(WORKERS) as pool:
        return list(pool.map(lambda member: price_change(*member, end, days, now), members))


def price_changes(given: ChangesInput, workspace: Path) -> ChangesOutput:
    end = window(given.as_of, given.days)
    return ChangesOutput(as_of=given.as_of, days=given.days, changes=nasdaq100_changes(end, given.days))


def screen_drops(given: DropsInput, workspace: Path) -> DropsOutput:
    end = window(given.as_of, given.days)
    if not 0 < given.min_drop_percent < 100:
        raise ValueError("min_drop_percent must be between 0 and 100")
    drops = [
        change for change in nasdaq100_changes(end, given.days) if change.change_percent <= -given.min_drop_percent
    ]
    drops.sort(key=lambda change: (change.change_percent, change.symbol))
    return DropsOutput(as_of=given.as_of, days=given.days, min_drop_percent=given.min_drop_percent, drops=drops)
