"""Every request this plugin makes of Nasdaq's quote API, api.nasdaq.com, which answers only a browser's
request. Its daily history comes back whole only for a range that ends today, so every request for
closes asks up to today and the caller keeps the days it needs."""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from datetime import date, datetime
from decimal import Decimal

API = "https://api.nasdaq.com/api"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko)"
    " Chrome/130 Safari/537.36",
    "Accept": "application/json",
}
TIMEOUT = 30  # seconds a request may go without an answer


def get_data(url: str, opener=urllib.request.urlopen) -> dict:
    """The `data` of Nasdaq's answer to ``url``; raises unless Nasdaq says it succeeded."""
    with opener(urllib.request.Request(url, headers=HEADERS), timeout=TIMEOUT) as response:
        body = json.load(response)
    status = body.get("status") or {}
    if status.get("rCode") != 200 or body.get("data") is None:
        raise RuntimeError(f"Nasdaq did not answer {url}: {status}")
    return body["data"]


def nasdaq100() -> list[tuple[str, str]]:
    """The current Nasdaq-100 members: (symbol, company name), as Nasdaq lists them."""
    rows = get_data(f"{API}/quote/list-type/nasdaq100")["data"]["rows"]
    if not rows:
        raise RuntimeError("Nasdaq listed no Nasdaq-100 members")
    return [(row["symbol"], row["companyName"]) for row in rows]


def closes(symbol: str, start: date, today: date) -> dict[date, Decimal]:
    """``symbol``'s close on each trading day from ``start`` through ``today``."""
    query = urllib.parse.urlencode(
        {"assetclass": "stocks", "fromdate": start.isoformat(), "todate": today.isoformat(), "limit": 9999}
    )
    rows = get_data(f"{API}/quote/{urllib.parse.quote(symbol)}/historical?{query}")["tradesTable"]["rows"] or []
    return {
        datetime.strptime(row["date"], "%m/%d/%Y").date(): Decimal(row["close"].lstrip("$").replace(",", ""))
        for row in rows
    }
